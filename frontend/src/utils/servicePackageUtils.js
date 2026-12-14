
export const getDuplicatePackageServices = (
  workItems,
  packageItems,
  selectedPackage
) => {
  const existingServiceIds = new Set(
    workItems.map((item) => String(item.service_item))
  )

  return packageItems.filter(
    (item) =>
      String(item.service_package) === String(selectedPackage) &&
      existingServiceIds.has(String(item.service_item))
  )
}
