import { useId, useState } from 'react'
import { Button, Icon } from '@/shared/ui'
import type { PrivacyNotice as Notice, PrivacyProvider } from '../types'

const BIG = 'text-base px-5 py-3'

function providerLine(p: PrivacyProvider) {
  const role = p.role === 'principal' ? 'la principal' : 'de respaldo, solo si la anterior está ocupada'
  return `${p.company}: ${p.models.join(', ')} (${role})`
}

/**
 * Aviso de privacidad antes de iniciar sesión: qué se manda a la IA de otras empresas y a quién. Sin «Acepto» no se
 * puede entrar (el backend también lo exige: app/privacidad.py). Pensado para quien casi no usa una computadora:
 * frases cortas y dos botones grandes.
 */
export function PrivacyNotice({
  notice,
  accepted,
  refused,
  onAccept,
  onRefuse,
}: {
  notice: Notice
  accepted: boolean
  refused: boolean
  onAccept: () => void
  onRefuse: () => void
}) {
  const titleId = useId()
  const [open, setOpen] = useState(false)

  if (accepted && !open)
    return (
      <p className="flex flex-wrap items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
        <Icon name="check" className="w-4 h-4 text-emerald-600" />
        Aceptaste el aviso de privacidad.
        <button type="button" className="underline" onClick={() => setOpen(true)}>
          Leerlo otra vez
        </button>
      </p>
    )

  return (
    <section aria-labelledby={titleId} className="rounded-2xl border border-slate-200 dark:border-slate-700 p-4 sm:p-5 text-sm">
      <h2 id={titleId} className="flex items-center gap-2 text-base font-semibold">
        <Icon name="shield" className="w-5 h-5 text-brand-600 dark:text-brand-300" />
        Antes de entrar: aviso de privacidad
      </h2>
      <p className="mt-2">
        IA voy usa la inteligencia artificial de <strong>otras empresas</strong> para revisar tu código y contestar tus preguntas. Para eso les manda parte de
        tu información por internet (por medio de su API).
      </p>

      <p className="mt-3 font-medium">Qué se manda</p>
      <ul className="mt-1 list-disc pl-5 space-y-0.5">
        <li>Partes del código de tus repositorios: los archivos que se revisan o se corrigen.</li>
        <li>Tus documentos de requisitos (PDF o Word) y las reglas de negocio de tu proyecto.</li>
        <li>Lo que le preguntas al asistente.</li>
      </ul>

      <p className="mt-3 font-medium">A quién se manda</p>
      <ul className="mt-1 list-disc pl-5 space-y-0.5">
        {notice.providers.map((p) => (
          <li key={p.company}>{providerLine(p)}</li>
        ))}
      </ul>

      <p className="mt-3">
        Esas empresas usan y guardan tus datos <strong>según sus propias políticas de privacidad</strong>, no las de IA voy. Si tienes dudas, lee esas
        políticas en sus sitios.
      </p>
      <p className="mt-2">Además, entras con tu cuenta de GitHub: IA voy lee tus repositorios con el permiso que le des.</p>
      <p className="mt-2 text-slate-500">Consejo: no analices código que tenga contraseñas o datos personales de otras personas.</p>

      <div className="mt-4 flex flex-wrap gap-3">
        <Button
          className={BIG}
          onClick={() => {
            onAccept()
            setOpen(false)
          }}
        >
          <Icon name="check" className="w-5 h-5" />
          Acepto
        </Button>
        <Button
          className={BIG}
          variant="secondary"
          aria-pressed={refused}
          onClick={() => {
            onRefuse()
            setOpen(false)
          }}
        >
          No acepto
        </Button>
      </div>
      {refused && (
        <p role="alert" className="mt-3 rounded-xl bg-amber-50 dark:bg-amber-500/10 px-3 py-2 text-amber-800 dark:text-amber-200">
          Sin aceptar el aviso no puedes usar IA voy: para revisar tu código hay que mandarlo a estos servicios. Si cambias de opinión, toca «Acepto».
        </p>
      )}
      <p className="mt-3 text-xs text-slate-400">Versión del aviso: {notice.version}</p>
    </section>
  )
}
