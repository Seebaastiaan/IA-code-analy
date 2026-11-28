import { useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { cn } from '@/shared/utils/cn'
import { Icon } from './Icon'

const WIDTH = 320
const MARGIN = 8

/**
 * Explicación corta junto a un título: se abre al pasar el mouse, con el teclado o al tocarla (móvil).
 * Se dibuja en `document.body` (posición fija) para que no la recorte un contenedor con `overflow-hidden` (la tabla de
 * reglas); si no cabe debajo del botón se abre hacia arriba, y nunca se sale de la pantalla.
 */
export function InfoTip({ label, text, children, className }: { label: string; text?: string; children: ReactNode; className?: string }) {
  const ref = useRef<HTMLButtonElement>(null)
  const tip = useRef<HTMLSpanElement>(null)
  const [pos, setPos] = useState<{ top: number; left: number } | null>(null)

  const show = () => {
    const r = ref.current?.getBoundingClientRect()
    if (!r) return
    const width = Math.min(WIDTH, window.innerWidth - 2 * MARGIN)
    const left = Math.max(MARGIN, Math.min(r.left + r.width / 2 - width / 2, window.innerWidth - width - MARGIN))
    setPos({ top: r.bottom + 6, left })
  }
  const hide = () => setPos(null)

  // Ya dibujada se conoce su alto: si no cabe debajo, va arriba del botón (o pegada al borde superior)
  useLayoutEffect(() => {
    const r = ref.current?.getBoundingClientRect()
    const h = tip.current?.offsetHeight
    if (!pos || !r || !h || pos.top + h <= window.innerHeight - MARGIN) return
    const top = Math.max(MARGIN, r.top - 6 - h)
    if (top !== pos.top) setPos({ ...pos, top })
  }, [pos])

  // Al desplazar la página la posición fija quedaría desfasada: se cierra
  useEffect(() => {
    if (!pos) return
    window.addEventListener('scroll', hide, true)
    window.addEventListener('resize', hide)
    return () => {
      window.removeEventListener('scroll', hide, true)
      window.removeEventListener('resize', hide)
    }
  }, [pos])

  return (
    <span className={cn('inline-flex align-middle', className)}>
      <button
        ref={ref}
        type="button"
        aria-label={text ? undefined : `Qué significa ${label}`}
        aria-expanded={!!pos}
        className="inline-flex items-center gap-1 text-slate-400 hover:text-brand-600 focus:outline-none focus-visible:text-brand-600 normal-case tracking-normal font-normal"
        onMouseEnter={show}
        onMouseLeave={hide}
        onFocus={show}
        onBlur={hide}
        onKeyDown={(e) => e.key === 'Escape' && hide()}
        onClick={(e) => {
          e.stopPropagation()
          show()
        }}
      >
        <Icon name="info" className="w-3.5 h-3.5" />
        {text && <span className="text-xs hover:underline">{text}</span>}
      </button>
      {pos &&
        createPortal(
          <span
            ref={tip}
            role="tooltip"
            style={{ position: 'fixed', top: pos.top, left: pos.left, width: Math.min(WIDTH, window.innerWidth - 2 * MARGIN), maxHeight: window.innerHeight - 2 * MARGIN }}
            className="z-[60] block overflow-y-auto rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 shadow-lg p-3 text-left text-xs leading-relaxed font-normal normal-case tracking-normal text-slate-600 dark:text-slate-300"
          >
            {children}
          </span>,
          document.body,
        )}
    </span>
  )
}
