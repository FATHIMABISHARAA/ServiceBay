
import { useRef, useState } from 'react'

function SignaturePad({ onChange, disabled = false }) {
  const canvasRef = useRef(null)
  const drawingRef = useRef(false)

  const [hasSignature, setHasSignature] = useState(false)
  const [saved, setSaved] = useState(false)

  const getPosition = (event) => {
    const canvas = canvasRef.current
    const rect = canvas.getBoundingClientRect()

    return {
      x: (event.clientX - rect.left) * (canvas.width / rect.width),
      y: (event.clientY - rect.top) * (canvas.height / rect.height),
    }
  }

  const startDrawing = (event) => {
    if (disabled) return

    const canvas = canvasRef.current
    const context = canvas.getContext('2d')
    const position = getPosition(event)

    canvas.setPointerCapture(event.pointerId)

    drawingRef.current = true
    setSaved(false)

    context.beginPath()
    context.moveTo(position.x, position.y)
  }

  const draw = (event) => {
    if (!drawingRef.current || disabled) return

    const canvas = canvasRef.current
    const context = canvas.getContext('2d')
    const position = getPosition(event)

    context.lineWidth = 3
    context.lineCap = 'round'
    context.lineJoin = 'round'
    context.strokeStyle = '#111827'

    context.lineTo(position.x, position.y)
    context.stroke()

    setHasSignature(true)
  }

  const stopDrawing = () => {
    if (!drawingRef.current) return

    drawingRef.current = false
  }

  const saveSignature = () => {
    if (disabled || !hasSignature) return

    const canvas = canvasRef.current
    const dataUrl = canvas.toDataURL('image/png')

    onChange(dataUrl)
    setSaved(true)
  }

  const clearSignature = () => {
    if (disabled) return

    const canvas = canvasRef.current
    const context = canvas.getContext('2d')

    context.clearRect(0, 0, canvas.width, canvas.height)

    setHasSignature(false)
    setSaved(false)
    onChange('')
  }

  return (
    <div>
      <div className="overflow-hidden rounded-lg border bg-white">
        <canvas
          ref={canvasRef}
          width={900}
          height={220}
          onPointerDown={startDrawing}
          onPointerMove={draw}
          onPointerUp={stopDrawing}
          onPointerCancel={stopDrawing}
          className={`block h-auto max-h-44 w-full touch-none ${            disabled ? 'cursor-not-allowed opacity-50' : 'cursor-crosshair'
          }`}
        />
      </div>

      <div className="mt-2 flex flex-wrap items-center justify-between gap-3">
        <p className="text-xs text-gray-500">
          {saved
            ? 'Signature saved'
            : hasSignature
              ? 'Signature drawn. Click Save Signature.'
              : 'Sign here using your finger, stylus or mouse.'}
        </p>

        <div className="flex gap-2">
          <button
            type="button"
            onClick={clearSignature}
            disabled={disabled || !hasSignature}
            className="rounded-lg border px-3 py-1.5 text-sm text-gray-700 hover:bg-gray-50 disabled:opacity-40"
          >
            Clear
          </button>

          <button
            type="button"
            onClick={saveSignature}
            disabled={disabled || !hasSignature || saved}
            className="rounded-lg bg-blue-600 px-3 py-1.5 text-sm text-white hover:bg-blue-700 disabled:opacity-40"
          >
            Save Signature
          </button>
        </div>
      </div>
    </div>
  )
}

export default SignaturePad
