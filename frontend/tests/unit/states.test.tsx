// @vitest-environment jsdom
import '@testing-library/jest-dom/vitest'
import { cleanup, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { afterEach, describe, expect, it } from 'vitest'
import { ApiError } from '@/shared/api/errors'
import { ErrorState } from '@/shared/ui'

const show = (error: unknown) =>
  render(
    <MemoryRouter>
      <ErrorState error={error} onRetry={() => {}} />
    </MemoryRouter>,
  )

afterEach(cleanup)

describe('ErrorState: «no hay nada» no se muestra como error', () => {
  it('repo que ya no está → elegir uno o hacer un preanálisis', () => {
    show(new ApiError(404, 'not_found', 'Repositorio no encontrado'))
    expect(screen.getByText('Elige un repositorio')).toBeInTheDocument()
    expect(screen.queryByText('No se pudo cargar la información')).not.toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Reintentar' })).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Nuevo preanálisis' })).toHaveAttribute('href', '/analyze')
    expect(screen.getByRole('link', { name: 'Ver repositorios' })).toHaveAttribute('href', '/repos')
  })

  it('repo sin reportes o sin clonar → estado vacío con preanálisis', () => {
    show(new ApiError(404, 'not_found', 'Este repositorio aún no tiene reportes'))
    expect(screen.getByText('Todavía no hay nada aquí')).toBeInTheDocument()
    cleanup()
    show(new ApiError(404, 'not_cloned', 'Este repositorio aún no se ha clonado. Vuelve a analizarlo.'))
    expect(screen.getByText('Este repositorio todavía no está listo')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Nuevo preanálisis' })).toBeInTheDocument()
  })

  it('otro 404 (p. ej. sin arnés) → vacío, con su mensaje y sin botones de repo', () => {
    show(new ApiError(404, 'no_harness', 'Todavía no hay arnés: propónlo con la IA o usa el del repo'))
    expect(screen.getByText('Todavía no hay nada aquí')).toBeInTheDocument()
    expect(screen.getByText(/Todavía no hay arnés/)).toBeInTheDocument()
    expect(screen.queryByRole('link', { name: 'Nuevo preanálisis' })).not.toBeInTheDocument()
  })

  it('un fallo de verdad sigue siendo error con «Reintentar»', () => {
    show(new ApiError(500, 'internal', 'Algo salió mal'))
    expect(screen.getByText('No se pudo cargar la información')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Reintentar' })).toBeInTheDocument()
  })
})
