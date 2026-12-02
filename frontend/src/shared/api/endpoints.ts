/** Rutas del backend (ver docs/FRONTEND_SPEC.md §6). */
export const EP = {
  auth: {
    privacy: '/api/auth/privacy',
    githubAuthorize: '/api/auth/github/authorize',
    githubCallback: '/api/auth/github/callback',
    logout: '/api/auth/logout',
    me: '/api/auth/me',
  },
  dashboard: '/api/dashboard',
  repos: {
    list: '/api/repos',
    remove: (id: string) => `/api/repos/${id}`,
    history: (id: string) => `/api/repos/${id}/history`,
    analyze: (id: string) => `/api/repos/${id}/analyze`,
    tree: (id: string) => `/api/repos/${id}/tree`,
    index: (id: string) => `/api/repos/${id}/index`,
    analyses: (id: string) => `/api/repos/${id}/analyses`,
  },
  analyze: '/api/analyze',
  jobs: {
    get: (id: string) => `/api/jobs/${id}`,
    retry: (id: string) => `/api/jobs/${id}/retry`,
    socket: (id: string) => `/ws/jobs/${id}`,
  },
  report: {
    get: (id: string) => `/api/report/${id}`,
    share: (id: string) => `/api/report/${id}/share`,
    export: (id: string) => `/api/report/${id}/export`,
    /** Matriz regla → estado → evidencia de un análisis (id puede ser 'latest' con ?repo=) */
    rules: (id: string) => `/api/report/${id}/reglas`,
  },
  file: '/api/file',
  /** Cambios guardados en la app que todavía no están en GitHub (se aplican de nuevo en cada análisis) */
  changes: (repoId: string) => `/api/repos/${repoId}/changes`,
  changesPatch: (repoId: string) => `/api/repos/${repoId}/changes/patch`,
  fix: '/api/fix',
  chat: '/api/chat',
  chatStream: '/api/chat/stream',
  diff: '/api/diff',
  config: (projectId: string) => `/api/projects/${projectId}/config`,
  /** Reglas de negocio: origen y carga desde Configuración (docs/adr/ADR-003) */
  rules: {
    project: (projectId: string) => `/api/projects/${projectId}/reglas`,
    /** Las reglas son de cada proyecto: se validan contra su repositorio y la plantilla lleva su nombre */
    validate: (projectId: string) => `/api/projects/${projectId}/reglas/validar`,
    template: (projectId: string) => `/api/projects/${projectId}/reglas/plantilla`,
    /** Las reglas como documento para leer y presentar (formato = html | md) */
    document: (projectId: string) => `/api/projects/${projectId}/reglas/documento`,
    /** Revisa las reglas de un repo antes de analizarlo (Nuevo análisis), sin clonarlo */
    precheck: '/api/reglas/revisar',
    /** Saca las reglas de un documento de requisitos (PDF, Word, Markdown) con IA */
    import: '/api/reglas/importar',
    /** POST: aprueba (o vuelve a borrador) reglas de las cargadas en la app */
    states: (projectId: string) => `/api/projects/${projectId}/reglas/estado`,
    /** PUT: las dudas que siguen abiertas de una regla (quitar una = resolverla) */
    doubts: (projectId: string, ruleId: string) => `/api/projects/${projectId}/reglas/${ruleId}/dudas`,
    control: (projectId: string) => `/api/projects/${projectId}/reglas/concordancia`,
    expected: (projectId: string, ruleId: string) => `/api/projects/${projectId}/reglas/${ruleId}/esperado`,
    write: (projectId: string) => `/api/projects/${projectId}/reglas/redactar`,
    answer: (projectId: string, ruleId: string) => `/api/projects/${projectId}/reglas/${ruleId}/respuesta`,
    contradiction: (projectId: string) => `/api/projects/${projectId}/reglas/contradiccion`,
    /** Reglas propuestas para un repo sin requisitos: GET (giros y lo que supone el programa) / POST (proponer o confirmar el giro) */
    proposal: (projectId: string) => `/api/projects/${projectId}/reglas/propuesta`,
    /** POST: «Sí, aplica» / «No aplica» a varias reglas propuestas de una vez */
    confirm: (projectId: string) => `/api/projects/${projectId}/reglas/confirmar`,
    /** Mapa del proyecto (endpoints, modelos, roles) leído del código sin IA */
    map: (projectId: string) => `/api/projects/${projectId}/reglas/mapa`,
    /** Arnés de pruebas: GET / POST (proponer con IA) / PUT (editar) / DELETE */
    harness: (projectId: string) => `/api/projects/${projectId}/reglas/arnes`,
    harnessFromRepo: (projectId: string) => `/api/projects/${projectId}/reglas/arnes/repo`,
    harnessSmoke: (projectId: string) => `/api/projects/${projectId}/reglas/arnes/humo`,
    harnessApprove: (projectId: string) => `/api/projects/${projectId}/reglas/arnes/aprobar`,
    /** Pruebas de las reglas generadas por IA voy: GET (lista) / POST (generar) */
    tests: (projectId: string) => `/api/projects/${projectId}/reglas/pruebas`,
    testsRun: (projectId: string) => `/api/projects/${projectId}/reglas/pruebas/correr`,
    testsApprove: (projectId: string) => `/api/projects/${projectId}/reglas/pruebas/aprobar`,
    testsUnapprove: (projectId: string) => `/api/projects/${projectId}/reglas/pruebas/desaprobar`,
    /** PUT (editar) / DELETE de la prueba de una regla */
    test: (projectId: string, ruleId: string) => `/api/projects/${projectId}/reglas/pruebas/${ruleId}`,
    /** GET / PUT de la matriz de permisos de una regla (la prueba sale de la tabla, sin IA) */
    testMatrix: (projectId: string, ruleId: string) => `/api/projects/${projectId}/reglas/pruebas/${ruleId}/matriz`,
    /** POST: dónde parece estar implementada la regla (IA, no cuenta) */
    testEvidence: (projectId: string, ruleId: string) => `/api/projects/${projectId}/reglas/pruebas/${ruleId}/evidencia`,
    /** POST: la IA propone el cambio en el CÓDIGO para que cumpla la regla (el documento manda); no guarda nada */
    testFixCode: (projectId: string, ruleId: string) => `/api/projects/${projectId}/reglas/pruebas/${ruleId}/corregir`,
    /** POST: prueba de fuerza con mutación dirigida (en segundo plano) */
    testsStrength: (projectId: string) => `/api/projects/${projectId}/reglas/pruebas/fuerza`,
    /** «Preparar todo» en el servidor: GET (estado) / POST (lanzar) / DELETE (detener) */
    prepare: (projectId: string) => `/api/projects/${projectId}/reglas/preparar`,
    /** Zip con reglas_negocio.toml, el arnés y las pruebas aprobadas */
    export: (projectId: string) => `/api/projects/${projectId}/reglas/exportar`,
  },
  github: {
    status: '/api/github/status',
    repos: '/api/github/repos',
    /** fullName = "owner/repo" */
    branches: (fullName: string) => `/api/github/repos/${fullName}/branches`,
  },
  health: '/api/health',
  team: {
    root: '/api/team',
    invites: '/api/team/invites',
    invite: (code: string) => `/api/team/invites/${code}`,
    join: '/api/team/join',
    member: (userId: string) => `/api/team/members/${userId}`,
    owner: (userId: string) => `/api/team/members/${userId}/owner`,
  },
  public: {
    get: (shareId: string) => `/api/public/r/${shareId}`,
    unlock: (shareId: string) => `/api/public/r/${shareId}/unlock`,
  },
} as const
