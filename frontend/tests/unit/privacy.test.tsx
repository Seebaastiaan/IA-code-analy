// @vitest-environment jsdom
import '@testing-library/jest-dom/vitest'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { LoginForm } from '@/features/auth/components/LoginForm'
import type { PrivacyNotice } from '@/features/auth/types'
import { acceptedVersion, clearAcceptance, hasAccepted, PRIVACY_VERSION, saveAcceptance } from '@/features/auth/utils/privacy'

const NOTICE: PrivacyNotice = {
  version: PRIVACY_VERSION,
  providers: [
    { company: 'OpenAI', models: ['GPT-6 Luna'], role: 'principal' },
    { company: 'Groq', models: ['Groq · Llama 3.3'], role: 'respaldo' },
  ],
}

function renderLogin() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <LoginForm />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

const githubButton = () => screen.getByRole('button', { name: /Continuar con GitHub/ })

beforeEach(() => {
  localStorage.clear()
  vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify(NOTICE), { status: 200, headers: { 'Content-Type': 'application/json' } })))
})

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

describe('aviso de privacidad: lo que se guarda en el navegador', () => {
  it('se guarda con su versión y una versión distinta cuenta como no aceptada', () => {
    expect(hasAccepted(PRIVACY_VERSION)).toBe(false)
    saveAcceptance(PRIVACY_VERSION, new Date('2026-11-29T10:00:00Z'))
    expect(JSON.parse(localStorage.getItem('iavoy-aviso-privacidad')!)).toEqual({ version: PRIVACY_VERSION, accepted_at: '2026-11-29T10:00:00.000Z' })
    expect(hasAccepted(PRIVACY_VERSION)).toBe(true)
    expect(hasAccepted('aviso-privacidad-v2')).toBe(false)
    clearAcceptance()
    expect(acceptedVersion()).toBeNull()
  })

  it('si el almacenamiento está bloqueado o dañado no truena', () => {
    localStorage.setItem('iavoy-aviso-privacidad', '{no es json')
    expect(acceptedVersion()).toBeNull()
    const spy = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new Error('bloqueado')
    })
    expect(() => saveAcceptance(PRIVACY_VERSION)).not.toThrow()
    spy.mockRestore()
  })
})

describe('pantalla de inicio de sesión', () => {
  it('sin aceptar el aviso, el botón de GitHub está deshabilitado y el aviso nombra a los proveedores', async () => {
    renderLogin()
    expect(screen.getByRole('heading', { name: /aviso de privacidad/ })).toBeInTheDocument()
    expect(await screen.findByText(/Groq: Groq · Llama 3.3/)).toBeInTheDocument()
    expect(screen.getByText(/OpenAI: GPT-6 Luna \(la principal\)/)).toBeInTheDocument()
    expect(screen.getByText(/según sus propias políticas de privacidad/)).toBeInTheDocument()
    expect(githubButton()).toBeDisabled()
  })

  it('«No acepto» explica que sin aceptar no se puede usar la app y deja el botón deshabilitado', () => {
    renderLogin()
    fireEvent.click(screen.getByRole('button', { name: 'No acepto' }))
    expect(screen.getByRole('alert')).toHaveTextContent('Sin aceptar el aviso no puedes usar IA voy')
    expect(githubButton()).toBeDisabled()
    expect(acceptedVersion()).toBeNull()
  })

  it('«Acepto» habilita el botón y guarda la versión aceptada', () => {
    renderLogin()
    fireEvent.click(screen.getByRole('button', { name: 'No acepto' }))
    fireEvent.click(screen.getByRole('button', { name: 'Acepto' }))
    expect(githubButton()).toBeEnabled()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
    expect(acceptedVersion()).toBe(PRIVACY_VERSION)
    expect(screen.getByText('Aceptaste el aviso de privacidad.')).toBeInTheDocument()
  })

  it('en la siguiente visita no vuelve a preguntar, salvo que el aviso cambie de versión', async () => {
    saveAcceptance(PRIVACY_VERSION)
    renderLogin()
    expect(githubButton()).toBeEnabled()
    cleanup()

    // El backend publica un aviso nuevo: hay que aceptarlo otra vez
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({ ...NOTICE, version: 'aviso-privacidad-v2' }), { status: 200 })))
    renderLogin()
    expect(await screen.findByText('Versión del aviso: aviso-privacidad-v2')).toBeInTheDocument()
    expect(githubButton()).toBeDisabled()
  })

  it('al entrar manda al backend la versión aceptada', async () => {
    saveAcceptance(PRIVACY_VERSION)
    const fetchMock = vi.fn(async (input: RequestInfo | URL) =>
      String(input).endsWith('/api/auth/privacy')
        ? new Response(JSON.stringify(NOTICE), { status: 200 })
        : new Response(JSON.stringify({ error: { code: 'privacy_not_accepted', message: 'Para entrar primero lee y acepta el aviso de privacidad' } }), { status: 428 }),
    )
    vi.stubGlobal('fetch', fetchMock)
    renderLogin()
    fireEvent.click(githubButton())
    // Si el backend dice que la versión ya no vale, se vuelve a mostrar el aviso
    expect(await screen.findByRole('button', { name: 'Acepto' })).toBeInTheDocument()
    const call = fetchMock.mock.calls.find(([url]) => String(url).endsWith('/api/auth/github/authorize'))!
    expect(JSON.parse(String((call as unknown as [string, RequestInit])[1].body))).toEqual({ privacy_notice: PRIVACY_VERSION })
    expect(acceptedVersion()).toBeNull()
    expect(githubButton()).toBeDisabled()
  })
})
