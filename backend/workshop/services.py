from decimal import Decimal, ROUND_DOWN, ROUND_HALF_UP
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from django.db.models import Max
from rest_framework.exceptions import ValidationError

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image as RLImage,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from .models import (
    ConsentLog,
    JobCard,
    JobPartItem,
    JobWorkItem,
    ServicePartKit,
    WorkshopSettings,
)


def calculate_line_amounts(quantity, unit_price, discount_amount, tax_percentage):
    qty = Decimal(str(quantity or 0))
    price = Decimal(str(unit_price or 0))
    discount = Decimal(str(discount_amount or 0))
    tax_pct = Decimal(str(tax_percentage or 0))

    line_subtotal = (qty * price).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    taxable_amount = max(Decimal("0.00"), line_subtotal - discount)
    tax_amount = (
        taxable_amount * tax_pct / Decimal("100")
    ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    line_total = taxable_amount + tax_amount
    return line_subtotal, discount, taxable_amount, tax_amount, line_total


def resolve_discount_amount(
    line_subtotal,
    discount_amount=None,
    discount_percentage=None,
):
    line_subtotal = Decimal(str(line_subtotal or 0))
    pct = Decimal(str(discount_percentage or 0))
    if pct > 0:
        amt = (line_subtotal * pct / Decimal("100")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        return amt, pct

    amt = Decimal(str(discount_amount or 0)).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    if line_subtotal > 0 and amt > 0:
        computed_pct = (amt * Decimal("100") / line_subtotal).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
    else:
        computed_pct = Decimal("0.00")
    return amt, computed_pct


def validate_user_discount_cap(user, gross_subtotal, total_discount):
    gross_subtotal = Decimal(str(gross_subtotal or 0))
    total_discount = Decimal(str(total_discount or 0))

    if total_discount < 0:
        raise ValidationError({
            "discount_amount": "Discount cannot be negative."
        })

    if total_discount > gross_subtotal:
        raise ValidationError({
            "discount_amount": "Discount cannot exceed the subtotal."
        })

    if user and (user.is_superuser or user.role == "ADMIN"):
        return

    if not user:
        return

    discount_limit = Decimal(str(user.max_discount_percentage or 0))
    maximum_discount = (
        gross_subtotal * discount_limit / Decimal("100")
    ).quantize(Decimal("0.01"), rounding=ROUND_DOWN)

    if total_discount > maximum_discount:
        raise ValidationError({
            "discount_amount": (
                f"Your maximum permitted discount is "
                f"{maximum_discount} ({discount_limit}%)."
            )
        })


def get_next_round_number(job_card):
    max_work_round = (
        JobWorkItem.objects.filter(job_card=job_card).aggregate(
            max_round=Max("round_number")
        )["max_round"]
        or 0
    )
    max_log_round = (
        ConsentLog.objects.filter(job_card=job_card).aggregate(
            max_round=Max("consent_round")
        )["max_round"]
        or 0
    )
    if job_card.status in [JobCard.Status.ESTIMATE, JobCard.Status.APPROVED]:
        return max(max_work_round, max_log_round, 1) + 1
    return max(max_work_round, 1)


def attach_service_part_kit(job_card, work_item, vehicle_segment):
    if not work_item.service_item_id:
        return []

    kits = list(
        ServicePartKit.objects.filter(
            service_item=work_item.service_item,
            is_active=True,
            is_deleted=False,
            part__is_active=True,
            part__is_deleted=False,
        )
        .filter(vehicle_segment__in=[vehicle_segment, ""])
        .select_related("part")
        .order_by("-vehicle_segment", "part__name")
    )

    seen_part_ids = set()
    created_parts = []

    for kit in kits:
        if kit.part_id in seen_part_ids:
            continue
        seen_part_ids.add(kit.part_id)

        is_selected = not kit.is_optional
        _, _, _, _, line_total = calculate_line_amounts(
            kit.quantity,
            kit.part.selling_price,
            Decimal("0.00"),
            kit.part.tax_rate,
        )

        part_item = JobPartItem.objects.create(
            job_card=job_card,
            work_item=work_item,
            service_part_kit=kit,

            part=kit.part,
            quantity=kit.quantity,
            unit_price=kit.part.selling_price,
            is_selected=is_selected,
            discount_percentage=Decimal("0.00"),
            discount_amount=Decimal("0.00"),
            tax_percentage=kit.part.tax_rate,
            line_total=line_total,
            consent_status=work_item.consent_status,
        )
        created_parts.append(part_item)

    return created_parts


def maybe_auto_approve_item(job_card, item, item_type, user):
    ws = WorkshopSettings.objects.first()
    if not ws or not ws.auto_approval_enabled:
        return False

    if item.consent_status != JobWorkItem.ConsentStatus.PENDING:
        return False

    if item_type == "work":
        _, _, _, _, work_total = calculate_line_amounts(
            item.quantity,
            item.labour_rate,
            item.discount_amount,
            item.tax_percentage,
        )
        linked_parts = list(
            JobPartItem.objects.select_for_update().filter(
                job_card=job_card,
                work_item=item,
            )
        )
        parts_total = sum(
            (
                calculate_line_amounts(
                    p.quantity,
                    p.unit_price,
                    p.discount_amount,
                    p.tax_percentage,
                )[4]
                for p in linked_parts
                if p.is_selected
            ),
            Decimal("0.00"),
        )
        combined_total = work_total + parts_total
        if combined_total > ws.auto_approval_threshold:
            return False

        ConsentLog.objects.create(
            job_card=job_card,
            item_type=ConsentLog.ItemType.WORK,
            work_item=item,
            decision=ConsentLog.ConsentDecision.APPROVED,
            consent_channel=ConsentLog.ConsentChannel.AUTO_THRESHOLD,
            consenting_person="Auto-Approval Threshold",
            consent_round=item.round_number or 1,
            quantity=item.quantity,
            unit_price=item.labour_rate,
            discount_amount=item.discount_amount,
            notes=f"Auto-approved within threshold Rs. {ws.auto_approval_threshold}.",
            recorded_by=user,
        )
        item.consent_status = JobWorkItem.ConsentStatus.APPROVED
        item.save(update_fields=["consent_status", "updated_at"])

        for part in linked_parts:
            if not part.is_selected:
                continue

            if part.consent_status == JobPartItem.ConsentStatus.APPROVED:
                continue
            ConsentLog.objects.create(
                job_card=job_card,
                item_type=ConsentLog.ItemType.PART,
                part_item=part,
                decision=ConsentLog.ConsentDecision.APPROVED,
                consent_channel=ConsentLog.ConsentChannel.AUTO_THRESHOLD,
                consenting_person="Auto-Approval Threshold",
                consent_round=item.round_number or 1,
                quantity=part.quantity,
                unit_price=part.unit_price,
                discount_amount=part.discount_amount,
                notes="Consent inherited via auto-approval threshold.",
                recorded_by=user,
            )
            part.consent_status = JobPartItem.ConsentStatus.APPROVED
            part.save(update_fields=["consent_status", "updated_at"])
        return True

    # Standalone part
    _, _, _, _, part_total = calculate_line_amounts(
        item.quantity,
        item.unit_price,
        item.discount_amount,
        item.tax_percentage,
    )
    if part_total > ws.auto_approval_threshold:
        return False

    ConsentLog.objects.create(
        job_card=job_card,
        item_type=ConsentLog.ItemType.PART,
        part_item=item,
        decision=ConsentLog.ConsentDecision.APPROVED,
        consent_channel=ConsentLog.ConsentChannel.AUTO_THRESHOLD,
        consenting_person="Auto-Approval Threshold",
        consent_round=1,
        quantity=item.quantity,
        unit_price=item.unit_price,
        discount_amount=item.discount_amount,
        notes=f"Auto-approved within threshold Rs. {ws.auto_approval_threshold}.",
        recorded_by=user,
    )
    item.consent_status = JobPartItem.ConsentStatus.APPROVED
    item.save(update_fields=["consent_status", "updated_at"])
    return True


def recalculate_job_card_totals(job_card):
    work_items = list(JobWorkItem.objects.filter(job_card=job_card))
    part_items = list(JobPartItem.objects.filter(job_card=job_card))

    subtotal = Decimal("0.00")
    line_discount_total = Decimal("0.00")
    tax_total = Decimal("0.00")

    pending_count = 0
    pending_total = Decimal("0.00")

    for w in work_items:
        line_sub, disc, _, tax_amt, line_tot = calculate_line_amounts(
            w.quantity, w.labour_rate, w.discount_amount, w.tax_percentage
        )
        if w.line_total != line_tot:
            w.line_total = line_tot
            w.save(update_fields=["line_total", "updated_at"])

        if w.consent_status == JobWorkItem.ConsentStatus.APPROVED:
            subtotal += line_sub
            line_discount_total += disc
            tax_total += tax_amt
        elif w.consent_status == JobWorkItem.ConsentStatus.PENDING:
            pending_count += 1
            pending_total += line_tot

    for p in part_items:
        line_sub, disc, _, tax_amt, line_tot = calculate_line_amounts(
            p.quantity, p.unit_price, p.discount_amount, p.tax_percentage
        )
        if p.line_total != line_tot:
            p.line_total = line_tot
            p.save(update_fields=["line_total", "updated_at"])

        if not p.is_selected:
            continue

        if p.consent_status == JobPartItem.ConsentStatus.APPROVED:
            subtotal += line_sub
            line_discount_total += disc
            tax_total += tax_amt
        elif p.consent_status == JobPartItem.ConsentStatus.PENDING:
            pending_count += 1
            pending_total += line_tot

    taxable_after_lines = max(Decimal("0.00"), subtotal - line_discount_total)
    if job_card.discount_percentage and job_card.discount_percentage > 0:
        job_discount = (
            taxable_after_lines * job_card.discount_percentage / Decimal("100")
        ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    else:
        job_discount = min(
            Decimal(str(job_card.discount_amount or 0)),
            taxable_after_lines,
        )

    if job_discount > 0 and taxable_after_lines > 0:
        ratio = (taxable_after_lines - job_discount) / taxable_after_lines
        effective_tax = (tax_total * ratio).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
    else:
        effective_tax = tax_total

    total_discount = line_discount_total + job_discount
    grand_total = max(
        Decimal("0.00"),
        subtotal - total_discount + effective_tax,
    )

    job_card.subtotal = subtotal
    job_card.discount_amount = job_discount
    job_card.tax_amount = effective_tax
    job_card.grand_total = grand_total
    job_card.save(
        update_fields=[
            "subtotal",
            "discount_amount",
            "tax_amount",
            "grand_total",
            "updated_at",
        ]
    )

    return {
        "subtotal": subtotal,
        "line_discount_total": line_discount_total,
        "job_discount_amount": job_discount,
        "total_discount": total_discount,
        "tax_amount": effective_tax,
        "grand_total": grand_total,
        "pending_count": pending_count,
        "pending_total": pending_total,
        "revised_total_if_approved": grand_total + pending_total,
    }


def build_estimate_pdf(estimate):
    job_card = estimate.job_card
    customer = job_card.customer
    vehicle = job_card.vehicle
    vehicle_model = vehicle.vehicle_model
    ws = WorkshopSettings.objects.first()

    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=16 * mm,
        leftMargin=16 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title=f"Estimate {estimate.estimate_number}",
        author="ServiceBay",
    )

    styles = getSampleStyleSheet()
    primary_hex = (ws.primary_colour if ws and ws.primary_colour else "#17365D")
    try:
        primary_color = colors.HexColor(primary_hex)
    except Exception:
        primary_color = colors.HexColor("#17365D")

    title_style = ParagraphStyle(
        "EstimateTitle",
        parent=styles["Title"],
        fontSize=17,
        alignment=TA_CENTER,
        textColor=primary_color,
        spaceAfter=4,
    )
    heading_style = ParagraphStyle(
        "EstimateHeading",
        parent=styles["Heading2"],
        fontSize=10,
        textColor=primary_color,
        spaceBefore=10,
        spaceAfter=5,
    )
    normal_style = ParagraphStyle(
        "EstimateNormal",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
    )
    small_style = ParagraphStyle(
        "EstimateSmall",
        parent=normal_style,
        fontSize=7.5,
        leading=10,
    )

    def safe_text(value):
        return escape(str(value or ""))

    def money(value):
        return f"Rs. {Decimal(str(value or 0)):,.2f}"

    story = []

    if ws and ws.logo:
        try:
            logo_path = Path(ws.logo.path)
            if logo_path.exists():
                logo_img = RLImage(str(logo_path), width=28 * mm, height=16 * mm, kind="proportional")
                logo_img.hAlign = "CENTER"
                story.append(logo_img)
                story.append(Spacer(1, 4))
        except Exception:
            pass

    workshop_name = ws.workshop_name if ws else "ServiceBay Workshop"
    story.append(Paragraph(safe_text(workshop_name), title_style))

    if ws:
        if ws.address:
            story.append(Paragraph(safe_text(ws.address), ParagraphStyle("WSAddr", parent=normal_style, alignment=TA_CENTER)))
        contact_parts = []
        if ws.phone:
            contact_parts.append(f"Phone: {safe_text(ws.phone)}")
        if ws.email:
            contact_parts.append(f"Email: {safe_text(ws.email)}")
        if ws.gstin:
            contact_parts.append(f"GSTIN: {safe_text(ws.gstin)}")
        if contact_parts:
            story.append(
                Paragraph(
                    " | ".join(contact_parts),
                    ParagraphStyle("WSContact", parent=normal_style, alignment=TA_CENTER),
                )
            )

    story.append(Spacer(1, 8))
    story.append(Paragraph("SERVICE ESTIMATE", title_style))

    estimate_details = [
        ["Estimate Number", safe_text(estimate.estimate_number), "Version", f"v{estimate.version}"],
        [
            "Date",
            estimate.created_at.strftime("%d %b %Y, %I:%M %p"),
            "Valid Until",
            estimate.valid_until.strftime("%d %b %Y") if estimate.valid_until else "—",
        ],
        ["Job Card", safe_text(job_card.job_card_number), "Status", safe_text(estimate.get_status_display())],
    ]
    details_table = Table(estimate_details, colWidths=[34 * mm, 55 * mm, 28 * mm, 61 * mm])
    details_table.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF0F6")),
            ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#EAF0F6")),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])
    )
    story.append(details_table)

    story.append(Paragraph("CUSTOMER & VEHICLE DETAILS", heading_style))
    cust_veh_rows = [
        ["Customer", safe_text(customer.name), "Reg. Number", safe_text(vehicle.registration_number)],
        [
            "Phone",
            safe_text(customer.phone),
            "Make / Model",
            safe_text(f"{vehicle_model.make.name} / {vehicle_model.name}"),
        ],
        [
            "Address",
            safe_text(customer.address or "—"),
            "Segment / Odo",
            f"{safe_text(vehicle_model.get_vehicle_segment_display())} | {job_card.odometer_reading:,} km",
        ],
    ]
    cust_veh_table = Table(cust_veh_rows, colWidths=[30 * mm, 59 * mm, 30 * mm, 59 * mm])
    cust_veh_table.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ])
    )
    story.append(cust_veh_table)

    story.append(Paragraph("REPORTED BY CUSTOMER", heading_style))
    complaints = list(estimate.complaints.all())
    if complaints:
        complaint_data = [["#", "Reported Complaint"]]
        for index, complaint in enumerate(complaints, start=1):
            complaint_data.append([str(index), Paragraph(safe_text(complaint.complaint_name), small_style)])
        complaint_table = Table(complaint_data, colWidths=[12 * mm, 166 * mm], repeatRows=1)
        complaint_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), primary_color),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ])
        )
        story.append(complaint_table)
    else:
        story.append(Paragraph("No complaints recorded.", normal_style))

    story.append(Paragraph("APPROVED SERVICES AND PARTS", heading_style))
    item_data = [["#", "Type", "Description", "Qty", "Rate", "Disc.", "Tax", "Line Total"]]
    tax_buckets = {}
    items = list(estimate.items.all())
    for index, item in enumerate(items, start=1):
        pct_key = f"{item.tax_percentage}%"
        tax_buckets[pct_key] = tax_buckets.get(pct_key, Decimal("0.00")) + item.tax_amount
        item_data.append([
            str(index),
            safe_text(item.get_item_type_display()),
            Paragraph(safe_text(item.description), small_style),
            str(item.quantity),
            money(item.unit_price),
            money(item.discount_amount),
            f"{item.tax_percentage}%\n({money(item.tax_amount)})",
            money(item.line_total),
        ])

    items_table = Table(
        item_data,
        colWidths=[8 * mm, 14 * mm, 56 * mm, 12 * mm, 22 * mm, 18 * mm, 22 * mm, 26 * mm],
        repeatRows=1,
    )
    items_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), primary_color),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (3, 1), (-1, -1), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ])
    )
    story.append(items_table)

    # Tax breakdown & Totals
    story.append(Spacer(1, 8))
    totals_data = [["Subtotal", money(estimate.subtotal)]]
    if estimate.discount_total and estimate.discount_total > 0:
        totals_data.append(["Discount", f"- {money(estimate.discount_total)}"])
    for rate_label, amt in sorted(tax_buckets.items()):
        if amt > 0:
            totals_data.append([f"Tax ({rate_label})", money(amt)])
    totals_data.append(["Total Tax", money(estimate.tax_total)])
    totals_data.append(["Grand Total", money(estimate.grand_total)])

    totals_table = Table(totals_data, colWidths=[45 * mm, 42 * mm], hAlign="RIGHT")
    last_idx = len(totals_data) - 1
    totals_table.setStyle(
        TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("FONTNAME", (0, last_idx), (-1, last_idx), "Helvetica-Bold"),
            ("BACKGROUND", (0, last_idx), (-1, last_idx), colors.HexColor("#EAF0F6")),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("LINEABOVE", (0, last_idx), (-1, last_idx), 1, primary_color),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ])
    )
    story.append(totals_table)

    # Advised / Declined work (snapshot if available, else live non-approved)
    story.append(Paragraph("ADVISED / DECLINED WORK (NOT INCLUDED IN TOTAL)", heading_style))
    advised_snapshots = list(estimate.advised_items.all())
    advised_data = [["Type", "Description", "Qty", "Status"]]
    if advised_snapshots:
        for adv in advised_snapshots:
            advised_data.append([
                safe_text(adv.get_item_type_display()),
                Paragraph(safe_text(adv.description), small_style),
                str(adv.quantity),
                safe_text(adv.consent_status),
            ])
    else:
        advised_work = list(
            job_card.work_items.exclude(
                consent_status=JobWorkItem.ConsentStatus.APPROVED
            ).select_related("service_item")
        )
        advised_parts = list(
            job_card.part_items.filter(
                is_selected=True,
            ).exclude(
                consent_status=JobPartItem.ConsentStatus.APPROVED
            ).select_related("part")
        )
        for w in advised_work:
            advised_data.append([
                "Service",
                Paragraph(safe_text(w.display_name), small_style),
                str(w.quantity),
                safe_text(w.get_consent_status_display()),
            ])
        for p in advised_parts:
            advised_data.append([
                "Part",
                Paragraph(safe_text(p.part.name), small_style),
                str(p.quantity),
                safe_text(p.get_consent_status_display()),
            ])

    if len(advised_data) > 1:
        advised_table = Table(advised_data, colWidths=[22 * mm, 96 * mm, 18 * mm, 42 * mm], repeatRows=1)
        advised_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#555555")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ])
        )
        story.append(advised_table)
    else:
        story.append(Paragraph("No pending, declined, or deferred work.", normal_style))

    story.append(Spacer(1, 12))
    terms_text = estimate.terms_text or (ws.terms_text if ws else "")
    if terms_text:
        story.append(Paragraph("TERMS & CONDITIONS", heading_style))
        for line in terms_text.splitlines():
            if line.strip():
                story.append(Paragraph(safe_text(line.strip()), small_style))

    document.build(story)
    buffer.seek(0)
    return buffer
