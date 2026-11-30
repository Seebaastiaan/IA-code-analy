# Graph Report - IA-code-analy  (2026-11-29)

## Corpus Check
- 404 files · ~317,843 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4626 nodes · 11683 edges · 188 communities (164 shown, 21 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 711 edges (avg confidence: 0.91)
- Token cost: 421,929 input · 0 output

## Community Hubs (Navigation)
- Inventario Demo App
- Rule Test Harness Builder
- Generated Rule Tests Store
- GitHub OAuth Client
- Reservas Demo App
- Rule Document Importer
- Shared UI Components
- Permission Matrix Rules
- Project Map & Smoke Test
- Rules API Router
- Frontend Mock DB
- Mock CRUD Rules
- Importer Tests & Attachments
- Rule Checking Engine
- Database & Migrations
- Business Rule Evidence
- Rule Test Generation
- Rules Store & Contradictions
- Proposed Rules (No Document)
- Harness Store & API Errors
- Config, Jobs & Workspace
- Modules & Share Tests
- Editor Patches & Fixes
- App Packages & Auth Tests
- Teams & Invites
- Inventario Answer-Key Tests
- LLM Provider Chain
- Rules TOML Parser v2
- Strength Test (Mutation)
- App Shell & Navigation
- RAG Index & Chunker
- Analysis Job Manager
- Rule Conflicts Detection
- Reservas Answer-Key Tests
- Static Analyzers
- Project Config File
- Reports & Rule Results
- Repos Feature UI
- Assistant Chat Router
- Assistant Tests
- router cluster
- test_reglas_pruebas cluster
- app cluster
- types cluster
- router cluster 2
- rules cluster
- reglas_respuestas cluster
- rules cluster 2
- reglas cluster
- scoring cluster
- app cluster 2
- familias cluster
- pipeline cluster
- auth cluster
- test_correcciones cluster
- store cluster
- router cluster 3
- test_reglas_preparar cluster
- ProposalCard cluster
- preparar cluster
- team cluster
- test_analysis cluster
- BITACORA_REGLAS_AUTOMATICAS cluster
- FRONTEND_SPEC cluster
- ReportTabs cluster
- types cluster 2
- test_mapa cluster
- ai_fix cluster
- conftest cluster
- package cluster
- types cluster 3
- session.store cluster
- ruleTests cluster
- reglas_store cluster
- clone cluster
- AutoVerifyCard cluster
- mapa cluster
- mapa cluster 2
- test_reglas_revision cluster
- ia_voy_reglas cluster
- PROPUESTA_REGLAS_VERIFICABLES cluster
- config.api cluster
- guards cluster
- reglas_store cluster 2
- misc cluster
- test_languages cluster
- router cluster 4
- preparar cluster 2
- Requisitos cluster
- team.api cluster
- review.test cluster
- tsconfig.app cluster
- workspace cluster
- informe-tecnico cluster
- file.api cluster
- rules cluster 3
- README cluster
- sandbox cluster
- catalogo-reglas cluster
- PROPUESTA_REGLAS_NEGOCIO cluster
- test_sandbox cluster
- conftest cluster 2
- test_jobs cluster
- ADR-003-reglas-de-negocio cluster
- HarnessCard cluster
- http cluster
- tsconfig.node cluster
- mapa cluster 3
- test_seguridad cluster
- package cluster 2
- types cluster 4
- index cluster
- mapa cluster 4
- fake cluster
- AGENTE_REGLAS_SIN_DOCUMENTO cluster
- types cluster 5
- Requerimientos cluster
- ADR-002-sandbox cluster
- github.api cluster
- steps cluster
- harness cluster
- sandbox cluster 2
- README cluster 2
- README cluster 3
- test_demos_reglas cluster
- BITACORA_REGLAS_AUTOMATICAS cluster 2
- ShareModal cluster
- reglas cluster 2
- reglas cluster 3
- reglas_pruebas cluster
- CHANGELOG cluster
- ComparePage cluster
- CodeEditor cluster
- RulesApprovalTable cluster
- index cluster 2
- mapa cluster 5
- sandbox cluster 3
- reglas_concordancia cluster
- useApplyFix cluster
- prepare cluster
- ia_voy_prototipo cluster
- pipeline cluster 2
- test_reglas_preparar cluster 2
- ADR-004-pruebas-generadas cluster
- CRITERIOS_DE_ANALISIS cluster
- package cluster 3
- mockServiceWorker cluster
- PublicReportPage cluster
- useToast cluster
- common cluster
- reglas_pruebas cluster 2
- generar_requerimientos_inventario cluster
- reporte-final cluster
- demos cluster
- package cluster 4
- ia_voy_fuerza cluster
- test_procesador cluster
- generar_requisitos_reservas cluster
- test_reglas_arnes cluster
- flujos.e2e cluster
- sandbox cluster 4
- test_reglas_generadas cluster
- .oxlintrc cluster
- score cluster
- store cluster 2
- ws cluster
- severities cluster
- format cluster
- auth cluster 2
- Toaster cluster
- navigation cluster
- misc cluster 2
- endpoints cluster
- categories cluster
- paths cluster
- tones cluster
- highlight cluster
- vite-env.d cluster
- tsconfig cluster
- preparar cluster 3
- test_permisos cluster
- __init__ cluster
- test_compare cluster
- grades cluster
- pyproject cluster

## God Nodes (most connected - your core abstractions)
1. `Settings` - 132 edges
2. `ApiError` - 104 edges
3. `LLM` - 77 edges
4. `Workspace` - 76 edges
5. `regla()` - 76 edges
6. `wait_done()` - 74 edges
7. `require_repo()` - 71 edges
8. `parse()` - 69 edges
9. `AnalysisStore` - 57 edges
10. `LlmError` - 53 edges

## Surprising Connections (you probably didn't know these)
- `ask()` --semantically_similar_to--> `Asistente RAG sobre el código (streaming SSE, fuentes archivo:línea)`  [INFERRED] [semantically similar]
  ia_voy_prototipo.html → docs/ia/informe-tecnico.md
- `Ambiguous deadline detection (un dia antes, dias habiles)` --references--> `5.3 Reminder 'un dia antes' (ambiguous)`  [INFERRED]
  CHANGELOG.md → backend/seed_data/reservas_demo/docs/Requisitos.pdf
- `updateWeights()` --semantically_similar_to--> `Previsualización del score en frontend (score.ts)`  [INFERRED] [semantically similar]
  ia_voy_prototipo.html → docs/ia/score.md
- `neg score category (business rules, weight 0 by default)` --conceptually_related_to--> `Weighted score (seg/test/prac/neg)`  [INFERRED]
  CHANGELOG.md → README.md
- `Weighted score (seg/test/prac/neg)` --conceptually_related_to--> `Score penalty scaling per 1000 lines`  [INFERRED]
  README.md → backend/README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **IA voy analysis pipeline (sandbox, rules, score, index)** — readme_analysis_pipeline, readme_sandbox, backend_readme_business_rules_step10, readme_weighted_score, readme_rag_assistant [EXTRACTED 1.00]
- **Automatic business-rule verification (extract, prepare, mutate, second opinion)** — changelog_reglas_auto, changelog_preparar_todo, changelog_prueba_de_fuerza, changelog_segunda_lectura, changelog_contradiction_detection [INFERRED 0.85]
- **Business-rules acceptance demo repos and answer keys** — backend_seed_data_inventario_demo_readme, backend_seed_data_inventario_demo_clave_referencia_esperado, backend_seed_data_reservas_demo_readme, backend_seed_data_reservas_demo_clave_referencia_esperado, backend_seed_data_reservas_demo_docs_requisitos [EXTRACTED 1.00]
- **Red de seguridad de la aprobación automática** — docs_plan_reglas_automatico_aprobacion_por_el_programa, docs_propuesta_reglas_verificables_prueba_de_fuerza, docs_bitacora_reglas_automaticas_revision_independiente, docs_bitacora_reglas_automaticas_cita_verificada, docs_bitacora_reglas_automaticas_freno_pruebas_propias, docs_agente_reglas_sin_documento_confirm_doubt [EXTRACTED 1.00]
- **Cadena de Preparar todo: arnés, humo, pruebas, fuerza y segunda opinión** — docs_plan_reglas_automatico_preparar_todo, docs_propuesta_reglas_verificables_arnes_de_pruebas, docs_propuesta_reglas_verificables_prueba_de_humo, docs_propuesta_reglas_verificables_pruebas_generadas, docs_propuesta_reglas_verificables_prueba_de_fuerza, docs_bitacora_reglas_automaticas_revision_independiente [EXTRACTED 1.00]
- **Propuesta de reglas sin documento: base CRUD + giro + ficha + confirmación** — docs_agente_reglas_sin_documento_reglas_propuestas, docs_agente_reglas_sin_documento_base_crud, docs_agente_reglas_sin_documento_paquete_del_giro, docs_agente_reglas_sin_documento_ficha, docs_agente_reglas_sin_documento_giro_sin_ia, docs_agente_reglas_sin_documento_confirm_doubt, docs_propuesta_reglas_verificables_mapa_del_proyecto [EXTRACTED 1.00]
- **Verificación determinista de reglas de negocio** — docs_adr_adr_003_reglas_de_negocio_reglas_negocio_toml, docs_adr_adr_003_reglas_de_negocio_niveles_verificacion, docs_adr_adr_003_reglas_de_negocio_plugin_ia_voy_reglas, docs_adr_adr_004_pruebas_generadas_ia_escribe_prueba_decide, docs_adr_adr_004_pruebas_generadas_aprobacion_pruebas, docs_adr_adr_004_pruebas_generadas_prueba_rota_vs_no_cumple, docs_adr_adr_002_sandbox_sandbox [EXTRACTED 0.95]
- **Pipeline de respuesta del asistente RAG** — docs_ia_informe_tecnico_asistente_rag, docs_ia_informe_tecnico_fragmentacion_ast, docs_ia_informe_tecnico_embeddings_sqlite, docs_ia_informe_tecnico_indexado_incremental, docs_ia_ajustes_prompt_prompt_v2, docs_ia_ajustes_prompt_validacion_fuentes, docs_ia_informe_tecnico_cadena_respaldo_modelos [EXTRACTED 0.95]
- **Modos del sandbox (off, wsl, docker)** — docs_adr_adr_002_sandbox_sandbox_off, docs_adr_adr_002_sandbox_sandbox_wsl, docs_adr_adr_002_sandbox_sandbox_docker, docs_qa_sandbox_docker_casos_sandbox_docker [EXTRACTED 0.95]

## Communities (188 total, 21 thin omitted)

### Community 0 - "Inventario Demo App"
Cohesion: 0.05
Nodes (119): ALMACEN, Db, Usuario actual (token Bearer) y permisos por rol., Dependencia que deja pasar solo a esos roles., requiere(), usuario_actual(), Datos de ejemplo para probar la interfaz (opcional): python -m…, sembrar() (+111 more)

### Community 1 - "Rule Test Harness Builder"
Cohesion: 0.03
Nodes (91): add_missing_imports(), assemble(), _body(), _compact_map(), context_files(), declared_imports(), demo_body(), _fixtures() (+83 more)

### Community 2 - "Generated Rule Tests Store"
Cohesion: 0.07
Nodes (82): Pruebas generadas de las reglas de negocio (`business_rule_tests`, una por…, Si el backend se reinició a media corrida: lo que quedó corriendo vuelve a…, La prueba vuelve a esperar revisión (deshacer «Aprobar prueba»); su corrida y…, RuleTestsStore, get_llm(), ActionOut, approve_tests(), _blocked() (+74 more)

### Community 3 - "GitHub OAuth Client"
Cohesion: 0.05
Nodes (50): Account, AsyncClient, GithubAuthError, GithubClient, GithubError, GithubUser, Exception, Response (+42 more)

### Community 4 - "Reservas Demo App"
Cohesion: 0.06
Nodes (63): conexion(), pagos_de_cliente(), respaldo(), _cliente_json(), crear_app(), _cuerpo(), _entero(), _fecha() (+55 more)

### Community 5 - "Rule Document Importer"
Cohesion: 0.05
Nodes (72): contradiction_comment(), Comentario con el que el importador marca dos reglas que el documento…, add_time_doubts(), answered_boundary_doubts(), _boundary_is_clear(), build_toml(), _by_title(), check_quotes() (+64 more)

### Community 6 - "Shared UI Components"
Cohesion: 0.06
Nodes (53): Button(), ButtonProps, Card(), CategoryChip(), Chip(), SeverityBadge(), StatusChip(), ChipList() (+45 more)

### Community 7 - "Permission Matrix Rules"
Cohesion: 0.05
Nodes (58): Action, _call(), from_dict(), looks_like_permissions(), Matrix, MatrixError, propose(), Exception (+50 more)

### Community 8 - "Project Map & Smoke Test"
Cohesion: 0.05
Nodes (60): ProjectMap, list_endpoint(), overlay(), Un GET sin parámetros, de preferencia con autenticación (prueba que `como(rol)`…, Prueba de humo del arnés (§7.4), determinista: depende del mapa y de los…, Archivos que se escriben sobre la copia del repo en el sandbox. `require_id` =…, smoke_test(), add_missing_imports() (+52 more)

### Community 9 - "Rules API Router"
Cohesion: 0.06
Nodes (63): _active(), project_map(), ConfirmBody, ContradictionChoice, contradictions_of(), ContradictionSide, ContradictionView, ControlItem (+55 more)

### Community 10 - "Frontend Mock DB"
Cohesion: 0.07
Nodes (56): cancelJob(), clamp(), config(), configs, dashboard(), defaultConfig, diff(), emit() (+48 more)

### Community 11 - "Mock CRUD Rules"
Cohesion: 0.07
Nodes (58): analyses(), findRepoByName(), getConfig(), getRepo(), removeRepo(), saveConfig(), CRUD_REPOS, CrudRepo (+50 more)

### Community 12 - "Importer Tests & Attachments"
Cohesion: 0.06
Nodes (52): Attachment, Archivo que acompaña al texto de un turno (p. ej. un PDF): Gemini lo lee…, find_documents(), Documentos del árbol (`ruta → tamaño`) que parecen de requisitos, los de…, b64(), cloner(), docx(), importar_archivo() (+44 more)

### Community 13 - "Rule Checking Engine"
Cohesion: 0.06
Nodes (54): is_test_path(), Archivo de pruebas (tests/, test_*.py, *_test.py)., _check_marked_contradictions(), check_rule(), _choice(), code_folders(), criterion_scenario(), declared_tests() (+46 more)

### Community 14 - "Database & Migrations"
Cohesion: 0.07
Nodes (47): ReportInput, connect(), get_db(), _migrate(), _migrate_teams(), Connection, Bases anteriores a los equipos: los repos eran de un usuario (UNIQUE user_id,…, main() (+39 more)

### Community 15 - "Business Rule Evidence"
Cohesion: 0.07
Nodes (43): BusinessRule, Propuesta por el programa y nadie ha dicho todavía que aplica., Regla humana u organizacional: fuera del código, no se verifica ni cuenta., RuleSet, _how_checked(), html(), markdown(), _quote_state() (+35 more)

### Community 16 - "Rule Test Generation"
Cohesion: 0.08
Nodes (47): fixtures_of(), generate(), Bloqueante (red). LlmError si Gemini falla; GenerationError si la respuesta no…, La prueba generada (o editada) sin ejecutarla: marcador, fixtures del arnés,…, test_path(), validate(), ClonerInventario, El clon es el repo demo del inventario. (+39 more)

### Community 17 - "Rules Store & Contradictions"
Cohesion: 0.11
Nodes (49): Row, El repo si es del equipo del usuario; 404 (no 403) para no revelar que existe., require_repo(), El texto sin los comentarios `# CONTRADICCIÓN` (para saber si lo demás es…, RulesStore, without_marked_contradictions(), answer_doubt(), Concordance (+41 more)

### Community 18 - "Proposed Rules (No Document)"
Cohesion: 0.06
Nodes (38): Asistente IA: índice del código (RAG en SQLite) y chat con Gemini / Groq., Answer, charges_money(), default_proposal(), _fold(), guess(), _prompt(), Reglas de negocio para un repo que no las tiene… (+30 more)

### Community 19 - "Harness Store & API Errors"
Cohesion: 0.11
Nodes (47): ApiError, repo_not_found(), HarnessStore, Arnés de las pruebas de reglas de negocio (`business_rule_harness`, uno por…, ApiError, Exception, Error con el formato que espera el frontend: `{"error": {"code", "message"}}`., _allowed() (+39 more)

### Community 20 - "Config, Jobs & Workspace"
Cohesion: 0.07
Nodes (32): Datos de análisis compartidos por tablero, reporte y editor (ver models.py y…, Reglas de negocio en la base de datos (docs/adr/ADR-003-reglas-de-negocio.md):…, Copia de trabajo de un repo analizado: el clon de app.analysis.clone…, _github_token(), Jobs de análisis. El paso 1 (clonar) es REAL: descarga el repo con git, usando…, Guarda el reporte con sus hallazgos (app.analyses) y las reglas de negocio, y…, _save_report(), _set_repo() (+24 more)

### Community 21 - "Modules & Share Tests"
Cohesion: 0.06
Nodes (35): apply_patches(), finding(), fixture, parametrize, Tablero, reportes y editor sobre el repo de demostración (Ruff, Bandit y Radon…, Igual que frontend/src/features/editor/utils/patches.ts (sin la búsqueda…, Repo de demostración del usuario "ana" (el que inicia sesión en conftest)., repo_id() (+27 more)

### Community 22 - "Editor Patches & Fixes"
Cohesion: 0.09
Nodes (47): diff_patches(), Expresa el cambio como parches de una línea (`Patch` del frontend): texto nuevo…, fix_kind(), auto | ia | None. Los reportes anteriores a las correcciones con IA solo tienen…, language_of(), ±`radius` líneas alrededor de `line` (1-based), en el formato de `SnippetLine`…, snippet(), locate() (+39 more)

### Community 23 - "App Packages & Auth Tests"
Cohesion: 0.08
Nodes (26): CloneResult, get_settings(), create_app(), FastAPI, DemoCloner, one_run(), outcome(), Mide «Preparar todo» de punta a punta con Gemini real y el sandbox… (+18 more)

### Community 24 - "Teams & Invites"
Cohesion: 0.11
Nodes (46): _check_can_leave(), create_invite(), get_team(), InvitePreview, InviteResponse, join(), JoinRequest, Member (+38 more)

### Community 25 - "Inventario Answer-Key Tests"
Cohesion: 0.13
Nodes (45): como(), comprar(), crear_producto(), Crea un producto como gerente. `stock_actual=` lo deja con esas existencias con…, `como("cajero")`: cliente autenticado con un usuario de ese rol (se crea la…, Registra una compra como almacenista. `cantidad` va en unidades de compra., vender(), parametrize (+37 more)

### Community 26 - "LLM Provider Chain"
Cohesion: 0.09
Nodes (33): _check(), LLM, LlmError, model_label(), model_labels(), _openai_content(), _parse(), partial_answer() (+25 more)

### Community 27 - "Rules TOML Parser v2"
Cohesion: 0.07
Nodes (34): parse(), Un escenario *Dado / Cuando / Entonces* (`[[regla.escenario]]`): el puente…, Línea (1-based) de cada encabezado `[[regla]]`, para ubicar los errores en el…, Avisos que no invalidan el archivo: campos obsoletos y reglas aprobadas con…, Reglas de un `reglas_negocio.toml`. RulesError (con la línea cuando se puede)…, El texto con los campos de una regla cambiados (`None` = quitarlo), sin tocar…, _rule_lines(), _rule_warnings() (+26 more)

### Community 28 - "Strength Test (Mutation)"
Cohesion: 0.09
Nodes (43): _byte_lines(), _called(), _callee(), _Candidate, candidates(), _constant_like(), _context(), _drop_line() (+35 more)

### Community 29 - "App Shell & Navigation"
Cohesion: 0.07
Nodes (25): AppShell(), useCurrentUser(), NAV, NavGroup, NavItem, Sidebar(), TopBar(), usePageTitle() (+17 more)

### Community 30 - "RAG Index & Chunker"
Cohesion: 0.08
Nodes (36): now_iso(), Id del repo del equipo del usuario con ese nombre ("owner/repo"); lo crea si no…, Chunk, chunk_file(), _node_start(), AST, _python(), Fragmentos del código para el índice. En Python se usa el `ast` de la librería… (+28 more)

### Community 31 - "Analysis Job Manager"
Cohesion: 0.12
Nodes (18): CloneError, Exception, _from_row(), Job, JobManager, Connection, Row, El job, corra en este proceso o en otro. Uno interrumpido (sin latido) queda en… (+10 more)

### Community 32 - "Rule Conflicts Detection"
Cohesion: 0.09
Nodes (39): conflicts(), _norm(), _overlap(), Línea de la terminal al terminar el paso., Las `rutas` de dos reglas comparten archivos (vacío = todo el repo)., Avisos de reglas que se contradicen (nadie puede cumplir las dos) o que están…, summary_line(), correr() (+31 more)

### Community 33 - "Reservas Answer-Key Tests"
Cohesion: 0.11
Nodes (36): Prueba DÉBIL sembrada a propósito (docs/PROPUESTA_REGLAS_VERIFICABLES.md §14,…, test_rn004_reserva_con_poca_anticipacion(), cita(), como(), `como("recepcion")`: siempre el mismo usuario de ese rol. `como("cliente")` =…, Respuesta de reservar `inicio` como `quien`. Usa el masaje y el profesional por…, Reserva que debe salir bien (si no, la prueba está rota). Devuelve la cita., reservar() (+28 more)

### Community 34 - "Static Analyzers"
Cohesion: 0.11
Nodes (37): AnalyzerError, apply_edits(), _auto_fix(), bandit_finding(), bandit_raw(), complexity(), fix_content(), _offsets() (+29 more)

### Community 35 - "Project Config File"
Cohesion: 0.12
Nodes (35): ConfigError, from_toml(), _items(), normalize(), _path(), _percent(), ProjectConfig, ValueError (+27 more)

### Community 36 - "Reports & Rule Results"
Cohesion: 0.10
Nodes (36): Analizadores que corrieron en el reporte (vacío = todos: reportes anteriores a…, report_analyzers(), BusinessRuleResult, BusinessRules, BusinessRulesSummary, get_business_rules(), _previous(), Analyses (+28 more)

### Community 37 - "Repos Feature UI"
Cohesion: 0.12
Nodes (24): reposApi, useRepo(), useRepos(), useRepoTree(), DeleteRepoDialog(), ancestors(), buildTree(), Folder (+16 more)

### Community 38 - "Assistant Chat Router"
Cohesion: 0.10
Nodes (32): Hit, Action, answer_question(), build_context(), chat(), chat_stream(), ChatRequest, ChatResponse (+24 more)

### Community 39 - "Assistant Tests"
Cohesion: 0.09
Nodes (32): ask(), context_of(), FakeLLM, llm(), make_llm(), fixture, parametrize, Asistente IA con un modelo falso: sin red ni cuota de Gemini. (+24 more)

### Community 40 - "router cluster"
Cohesion: 0.11
Nodes (32): Finding, finding_view(), check_password(), create_share(), FailedAttempts, get_failed_attempts(), hash_password(), _iso() (+24 more)

### Community 41 - "test_reglas_pruebas cluster"
Cohesion: 0.09
Nodes (32): combine(), hint_for(), Estado de la regla con su patrón y sus pruebas (`reason` = por qué no se…, RuleResult, test_estados_nuevos_y_su_prioridad(), calidad(), cloner(), ClonerConPruebas (+24 more)

### Community 42 - "app cluster"
Cohesion: 0.19
Nodes (33): alertas(), api(), avisar(), bitacora(), cantidad(), cargarProductos(), carrito, compras() (+25 more)

### Community 43 - "types cluster"
Cohesion: 0.13
Nodes (22): analysisApi, ALL, AnalyzeForm(), JobPill(), JobView(), logClass(), StepState, Terminal() (+14 more)

### Community 44 - "router cluster 2"
Cohesion: 0.13
Nodes (32): now_iso(), analyze(), AnalyzeRequest, _analyzers(), cancel_job(), fallback_service(), get_jobs(), health() (+24 more)

### Community 45 - "rules cluster"
Cohesion: 0.13
Nodes (26): DocumentDropzone(), ImportNotice(), FormRules, RulesModal(), RulesPrecheck(), TONE, useDebounced(), Editor() (+18 more)

### Community 46 - "reglas_respuestas cluster"
Cohesion: 0.10
Nodes (30): ndarray, Matriz (n, 768) float32 con filas normalizadas (con dimensión < 3072 Gemini no…, _fold(), Para comparar frases: sin acentos, mayúsculas, signos ni espacios repetidos (un…, answer_text(), apply(), close(), is_confirmation() (+22 more)

### Community 47 - "rules cluster 2"
Cohesion: 0.09
Nodes (24): Mutate, RuleTestsCard(), useActions(), Crosscheck, GeneratedTest, HarnessOrigin, RuleLevel, SmokeStatus (+16 more)

### Community 48 - "reglas cluster"
Cohesion: 0.10
Nodes (30): AppNote, drafts_note(), LinkedTest, merge_app_tests(), _outcome(), plugin_tests(), Pruebas del `reglas.json` que escribe el plugin en el sandbox; None si falta o…, Resultado de la prueba según el plugin. Desde la versión 2 trae el tipo de la… (+22 more)

### Community 49 - "scoring cluster"
Cohesion: 0.11
Nodes (25): missing_paths(), Avisos de `rutas` que no corresponden a ningún archivo del proyecto (la regla…, Reemplaza lo guardado para el reporte., business_score(), category_scores(), _clamp(), effective_coverage(), global_score() (+17 more)

### Community 50 - "app cluster 2"
Cohesion: 0.21
Nodes (30): agenda(), anticipos(), api(), avisar(), catalogos(), citas(), consecuencia(), correos() (+22 more)

### Community 51 - "familias cluster"
Cohesion: 0.11
Nodes (26): auto_fix_note(), english(), family(), Ruff y Bandit en español para lo que no está en el catálogo…, La nota de la corrección automática en español (Ruff la escribe en inglés:…, bandit_message(), Mensajes de los hallazgos en español. Ruff y Bandit escriben sus mensajes en…, Mensaje de Ruff en español. Si no está en el catálogo y sigue en inglés, el de… (+18 more)

### Community 52 - "pipeline cluster"
Cohesion: 0.12
Nodes (29): _is_test(), CoverageInput, build(), chosen(), _clamp(), _deps_file(), _is_tooling(), _last_line() (+21 more)

### Community 53 - "auth cluster"
Cohesion: 0.13
Nodes (29): AuthorizeResponse, _b64(), CallbackRequest, current_user_id(), github_authorize(), github_callback(), _initials(), issue_token() (+21 more)

### Community 54 - "test_correcciones cluster"
Cohesion: 0.11
Nodes (25): bump_requirement(), fix_version(), `paquete==1.0` → `paquete==<version>`; otro especificador (o ninguno) →…, demo(), fake_llm(), FakeLLM, finding(), fix() (+17 more)

### Community 55 - "store cluster"
Cohesion: 0.09
Nodes (12): get_analysis_store(), Connection, Dependencias comunes: store de análisis, jobs en curso y acceso a repos…, AnalysisStore, Connection, Row, Últimos `limit` reportes, del más antiguo al más reciente., El hallazgo sigue presente pero en otra línea (el archivo se editó). (+4 more)

### Community 56 - "router cluster 3"
Cohesion: 0.16
Nodes (28): Repo, Scores, Repo, Row, Hallazgos sin las reglas ignoradas ni las rutas excluidas, ordenados por…, Score del reporte con sus hallazgos abiertos y no ignorados (`findings` ya…, repo_view(), report_scores() (+20 more)

### Community 57 - "test_reglas_preparar cluster"
Cohesion: 0.15
Nodes (16): Job, _work(), _NoConn, Lo mínimo de las rutas de reglas, arnés y pruebas que usa el flujo., _row(), Rutas, _test(), test_aprueba_solas_solo_las_pruebas_fuertes_que_coinciden_con_la_lectura() (+8 more)

### Community 58 - "ProposalCard cluster"
Cohesion: 0.12
Nodes (21): projectRulesQuery(), proposalQuery(), rulesApi, ContradictionsCard(), ProposalCard(), ServiceCard(), ServiceSteps(), TopicGroup() (+13 more)

### Community 59 - "preparar cluster"
Cohesion: 0.14
Nodes (27): _current(), get_optional_llm(), get_prepare(), is_weak(), _out(), _path(), PrepareView, Analyses (+19 more)

### Community 60 - "team cluster"
Cohesion: 0.10
Nodes (19): base, customUser, demoUser, fromStorage(), storedName(), branches, repos, ago() (+11 more)

### Community 61 - "test_analysis cluster"
Cohesion: 0.11
Nodes (23): parametrize, test_analisis_guarda_reporte_y_aparece_en_repos(), test_arbol_sin_clon(), test_arbol_y_archivos_del_clon(), test_cada_usuario_ve_solo_sus_repos(), test_cancelar(), test_clonado_real_cuenta_py_y_guarda_commit(), test_eliminar_repositorio_borra_todo_lo_suyo() (+15 more)

### Community 62 - "BITACORA_REGLAS_AUTOMATICAS cluster"
Cohesion: 0.11
Nodes (27): Bitácora de las reglas automáticas, Validadores de calidad de pruebas generadas (reglas_pruebas.quality_errors), Casos de control y panel de concordancia (reglas_concordancia.py, ConcordanceCard), Confianza por regla (alta, media, baja), El documento manda / Corregir con IA (pruebas.fix_code_for_rule), Repo ajeno iTsS4ma/f1-pitwall (Flask con plantillas), Freno: un «no cumple» no se aprueba solo si el repo trae pruebas propias de la regla, Modelo de respaldo Gemini 3.1 Flash Lite (más débil) cuando el principal se satura (+19 more)

### Community 63 - "FRONTEND_SPEC cluster"
Cohesion: 0.11
Nodes (27): Despliegue con Cloudflare Tunnel, Variables de backend/.env (FRONTEND_URL, SECRET_KEY, TOKEN_ENCRYPTION_KEY...), Cloudflare Tunnel (publicación sin abrir puertos), OAuth App de GitHub de producción, SANDBOX=docker obligatorio con personas ajenas al equipo, IA voy: Especificación del Frontend, Layouts AppShell y SoloLayout, Asistente IA con RAG (fuentes archivo:línea, respaldo Groq) (+19 more)

### Community 64 - "ReportTabs cluster"
Cohesion: 0.16
Nodes (20): exportReport(), EXT, reportQuery(), useReport(), ReportHeader(), ReportHeaderProps, CAT_OPTIONS, ComplexityTab() (+12 more)

### Community 65 - "types cluster 2"
Cohesion: 0.09
Nodes (25): concordanceQuery(), ConcordanceCard(), CONFIDENCE, OUTCOME, Contradiction, ControlExpected, ControlItem, MatrixAction (+17 more)

### Community 66 - "test_mapa cluster"
Cohesion: 0.18
Nodes (25): build(), find_source_root(), _is_web(), Path, Mapa del repo en `root`. `files` = rutas relativas (las del clon); None =…, La carpeta declara un framework web en sus archivos de dependencias., Carpeta del repo donde está el código ("" = la raíz). Si la raíz no tiene…, Lo mismo que `source_root`, mirando la carpeta (solo el primer nivel). (+17 more)

### Community 67 - "ai_fix cluster"
Cohesion: 0.13
Nodes (25): ai_fix(), apply_ai_edits(), _block(), _check_python(), clean_replacement(), _eol(), _indent(), _insert_imports() (+17 more)

### Community 68 - "conftest cluster"
Cohesion: 0.12
Nodes (21): api(), TestClient, Cliente sin usuario. Sin `with`: no corre el arranque de la app (que usa la…, api(), app(), buzon(), clave(), crear_profesional() (+13 more)

### Community 69 - "package cluster"
Cohesion: 0.09
Nodes (22): msw, workerDirectory, name, private, type, version, clsx, jsdom (+14 more)

### Community 70 - "types cluster 3"
Cohesion: 0.15
Nodes (19): chatApi, useIndexInfo(), ChatMessageItem(), ChatMessageItemProps, TypingIndicator(), buildSuggestions(), GENERIC_SUGGESTIONS, AssistantPage() (+11 more)

### Community 71 - "session.store cluster"
Cohesion: 0.17
Nodes (16): authApi, GithubMark(), LoginForm(), LoginHero(), PendingLogin, takePendingLogin(), useGithubLogin(), GithubCallbackPage() (+8 more)

### Community 72 - "ruleTests cluster"
Cohesion: 0.20
Nodes (25): ACTIONS, approveTests(), Busy, check(), codeFor(), editTest(), evidences, explainRule() (+17 more)

### Community 73 - "reglas_store cluster"
Cohesion: 0.08
Nodes (11): _now(), `None` quita el caso de control., Código nuevo: la prueba de humo y la aprobación anteriores dejan de valer (son…, Edición a mano: conserva los supuestos y el modelo, pero vuelve a pedir la…, Solo si el arnés sigue siendo el que se probó (si lo editaron mientras corría,…, Prueba nueva (o regenerada): la corrida, la aprobación y la prueba de fuerza…, Edición a mano: es una prueba (aunque antes fuera «no implementada») y hay que…, `hashes` = regla → hash del código que se va a correr. (+3 more)

### Community 74 - "clone cluster"
Cohesion: 0.16
Nodes (22): clone(), clone_dir(), Cloner, clones_root(), _explain(), _force_remove(), _git_env(), promote() (+14 more)

### Community 75 - "AutoVerifyCard cluster"
Cohesion: 0.13
Nodes (18): ruleTestsQuery(), useRuleTests(), AutoVerifyCard(), HOW, plural(), ReviewCard(), AutoStatus, AutoStep (+10 more)

### Community 76 - "mapa cluster"
Cohesion: 0.13
Nodes (11): _Builder, Integration, _Module, (módulo, variable) del router o app `var` usado en `m`: propio o importado…, La función `name` si un solo módulo del proyecto (fuera de las pruebas) la…, (módulo, variable) del router que se incluye: `productos`, `rutas.router`,…, _renders_html(), code_checks() (+3 more)

### Community 77 - "mapa cluster 2"
Cohesion: 0.20
Nodes (14): _depends_in(), Endpoint, _last(), _last_name(), _name(), AST, AsyncFunctionDef, FunctionDef (+6 more)

### Community 78 - "test_reglas_revision cluster"
Cohesion: 0.12
Nodes (19): cloner(), ClonerConReglas, fixture, El repo de prueba de conftest más un reglas_negocio.toml., cloner(), fixture, Reglas de negocio al cargar el repo (Nuevo análisis): revisión sin clonar (POST…, El repo de conftest más reglas_negocio.toml (REGLAS) y app/pagos/cobro.py. (+11 more)

### Community 79 - "ia_voy_reglas cluster"
Cohesion: 0.12
Nodes (14): block_network(), _blocked(), _ids(), _message(), Exception, pytest_configure(), Plugin de pytest de IA voy: nivel **pruebas** de las reglas de negocio…, Guarda el tipo de la excepción (el reporte solo trae el texto). No devuelve… (+6 more)

### Community 80 - "PROPUESTA_REGLAS_VERIFICABLES cluster"
Cohesion: 0.18
Nodes (22): Campo origen = "propuesta" agregado a V2_FIELDS, Preparar todo (app/projects/preparar.py), Propuesta: reglas de negocio verificables (v2), Arnés de pruebas (conftest.py con api, como, preparar, reloj, buzon), Escenarios [[regla.escenario]] Dado / Cuando / Entonces, Estados de una regla (cumple, no cumple, no implementada, prueba rota, sin verificar, fuera del código), Formato reglas_negocio.toml v2 (tipo, estado, fuente, dudas), Generación en dos pasos: requisito → escenario → código (arXiv 2406.07021) (+14 more)

### Community 81 - "config.api cluster"
Cohesion: 0.21
Nodes (15): configApi, configQuery(), useConfig(), useHealth(), Services(), SettingsForm(), SettingsFormProps, SettingsPage() (+7 more)

### Community 82 - "guards cluster"
Cohesion: 0.10
Nodes (3): RedirectIfAuth(), RequireAuth(), router

### Community 83 - "reglas_store cluster 2"
Cohesion: 0.10
Nodes (5): EvidenceStore, Connection, Row, Evidencia de apoyo por regla (`business_rule_evidence`,…, None = el análisis es anterior a las reglas de negocio (no se revisaron).

### Community 84 - "misc cluster"
Cohesion: 0.17
Nodes (19): Progress, BaseModel, Modelos compartidos del contrato (frontend/src/shared/types/common.ts,…, SnippetLine, Thresholds, Weights, get_config(), ProjectConfigBody (+11 more)

### Community 85 - "test_languages cluster"
Cohesion: 0.16
Nodes (17): detect(), Language, Path, python_files(), Lenguajes del repo clonado, por extensión. IA voy analiza solo Python: sirve…, Lenguajes con su número de archivos, de más a menos., summary(), FilesCloner (+9 more)

### Community 86 - "router cluster 4"
Cohesion: 0.17
Nodes (20): analyses(), AnalysisOption, diff(), DiffRequest, DiffResponse, _fecha(), fingerprint(), label() (+12 more)

### Community 87 - "preparar cluster 2"
Cohesion: 0.20
Nodes (11): Flow, Exception, T, El flujo se detiene a propósito: un paso no pudo seguir o el equipo pulsó…, Un «Preparar todo»: cada paso abre su propia conexión corta (como los demás…, La segunda opinión de una regla. Si la IA no responde (tiempo agotado,…, Espera a que termine un trabajo en segundo plano del servidor (prueba de humo,…, Corre la prueba de humo del arnés actual y espera su resultado. (+3 more)

### Community 88 - "Requisitos cluster"
Cohesion: 0.16
Nodes (21): ESPERADO.md (Reservas demo expected result), Reservas contradictions table (4.2/4.3 vs 7.1, 4.2 vs 7.2), Seeded weak test test_rn004_debil (prueba de fuerza, fase 5), Reservas RN-001 no overlapping professional appointments (seeded: only same start time), Reservas RN-007 cancel >= 24 h refunds all (seeded: uses >), Reservas RN-013 client sees only own appointments (seeded: GET /citas/<id> no owner check), Reservas RN-014 lock after 3 failed attempts (seeded: > INTENTOS_MAXIMOS), Reservas RN-015 role permissions (24 cells) (+13 more)

### Community 89 - "team.api cluster"
Cohesion: 0.22
Nodes (13): TEAM_KEY, teamApi, useInvitePreview(), useTeam(), useTeamMutation(), JoinTeamPage(), RenameForm(), TeamPage() (+5 more)

### Community 90 - "review.test cluster"
Cohesion: 0.10
Nodes (6): BODY, base, SRC, finding(), report(), vitest

### Community 91 - "tsconfig.app cluster"
Cohesion: 0.10
Nodes (20): compilerOptions, allowArbitraryExtensions, allowImportingTsExtensions, erasableSyntaxOnly, jsx, lib, module, moduleDetection (+12 more)

### Community 92 - "workspace cluster"
Cohesion: 0.16
Nodes (13): not_found(), ApiError, Path, `ruta → tamaño` de los archivos con esas extensiones (también binarios, como…, Ruta absoluta de un archivo del repo; rechaza salir de la copia y las rutas…, Guarda respaldando antes la versión anterior en…, Archivos de texto del repo (rutas posix), sin carpetas ocultas, entornos ni…, Workspace (+5 more)

### Community 93 - "informe-tecnico cluster"
Cohesion: 0.14
Nodes (20): Ajustes del prompt con el set de evaluación, Fragmentos con líneas numeradas, Prompt del asistente v2 (SYSTEM), El contenido del repo es dato, no instrucción, Temperatura 0.2, Validación de fuentes (rangos permitidos, descarte en backend), Set de evaluación del asistente, Criterios (correcta, fuentes válidas, sin inventar, acción correcta, formato, tiempo al primer texto) (+12 more)

### Community 94 - "file.api cluster"
Cohesion: 0.22
Nodes (14): fileApi, fileQuery(), useFile(), FileSelect(), FileTree(), FileTreeProps, useSaveFile(), EditorPage() (+6 more)

### Community 95 - "rules cluster 3"
Cohesion: 0.18
Nodes (17): reportRulesQuery(), useProjectRules(), useReportRules(), RulesSettings(), FILTERS, RuleDetail(), RulesTab(), BusinessRuleResult (+9 more)

### Community 96 - "README cluster"
Cohesion: 0.14
Nodes (19): CI workflow (ci.yml), CI job: Backend (pytest + Ruff), CI job: Frontend Playwright e2e (MSW mocked backend), CI job: Frontend (build + Vitest + lint), Chat answers with validated archivo:linea sources, Score penalty scaling per 1000 lines, neg score category (business rules, weight 0 by default), Release 1.0.0 (Sprint 9 code freeze) (+11 more)

### Community 97 - "sandbox cluster"
Cohesion: 0.16
Nodes (18): parse_audit(), parse_coverage(), parse_junit(), Sandbox de los pasos que EJECUTAN código del repo analizado: entorno `uv`,…, Ruta del repo a partir de una relativa a la carpeta del código (`backend/` +…, El reglas.json del plugin con los archivos y nodeids desde la raíz del repo (si…, {archivo: (líneas ejecutadas, sentencias)} del coverage.json., rebase_tests() (+10 more)

### Community 98 - "catalogo-reglas cluster"
Cohesion: 0.12
Nodes (19): Categoría de score Reglas de negocio (neg), Archivo reglas_negocio.toml, Catálogo de reglas y severidades, fix_kind (auto determinista / ia por LLM), Grados de complejidad ciclomática Radon (A–F), Hallazgo pip-audit (paquete con aviso PYSEC/GHSA), Mapeo de severidad Bandit (HIGH/MEDIUM/LOW), Penalización por severidad (seg 12/6/2, prac 6/3/1) (+11 more)

### Community 99 - "PROPUESTA_REGLAS_NEGOCIO cluster"
Cohesion: 0.18
Nodes (19): Camino externo docs/Requisitos_propuestos.md (pendiente), Cita verificada (reglas_importar.quote_found), Reglas que salen solas al analizar (projects/reglas_auto.py), Plan: importar reglas de negocio desde un documento, Detección de documentos de requisitos en el árbol (Precheck.documentos), Endpoint POST /api/reglas/importar, D1: Gemini solo lee el documento y propone; no decide si se cumple, D3/D4: Gemini devuelve JSON con esquema; el backend arma el TOML y numera RN-### (+11 more)

### Community 100 - "test_sandbox cluster"
Cohesion: 0.20
Nodes (12): El entorno se creó: los resultados son del repo (si no, falló el sandbox mismo…, SandboxOutput, analyze(), fake_run(), FakeRun, fixture, Sandbox de pytest, coverage y pip-audit (app.analysis.sandbox): lectura de…, Sandbox que ya terminó, con los resultados de arriba. (+4 more)

### Community 101 - "conftest cluster 2"
Cohesion: 0.16
Nodes (16): dec(), PreparacionFallida, preparar(), Decimal, Exception, fixture, Arnés de las pruebas de reglas de negocio…, El *Dado* del escenario no se pudo preparar: la prueba está rota, no el código. (+8 more)

### Community 102 - "test_jobs cluster"
Cohesion: 0.18
Nodes (16): fixture, Jobs persistentes (tabla jobs) y analizadores elegidos. "Otro worker" = otra…, Segundo worker: misma base y sesión, otro JobManager., start(), test_cancelar_desde_otro_worker(), test_job_interrumpido_se_ve_como_error_y_se_reintenta(), test_otro_worker_ve_el_job_terminado(), test_quitar_repo_cancelado_limpia_un_clon_que_termina_tarde() (+8 more)

### Community 103 - "ADR-003-reglas-de-negocio cluster"
Cohesion: 0.14
Nodes (18): ADR-001 · El código determinista detecta; la IA solo explica, Endpoint de diagnóstico por IA (Sprint 3, retirado), Historial de análisis por repositorio, La IA solo explica y responde, Motor determinista (Ruff, Radon, Bandit, pip-audit, pytest, coverage), ADR-003 · Reglas de negocio declaradas y verificadas, DSL / motor de reglas propio (descartado), Estados de regla (Cumple, No cumple, Sin verificar) (+10 more)

### Community 104 - "HarnessCard cluster"
Cohesion: 0.16
Nodes (16): harnessQuery(), useHarness(), Editor(), HarnessCard(), MapLine(), Smoke(), Start(), Harness (+8 more)

### Community 105 - "http cluster"
Cohesion: 0.17
Nodes (14): ApiError, API_URL, buildUrl(), download(), getToken(), http, onUnauthorized(), openDocument() (+6 more)

### Community 106 - "tsconfig.node cluster"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 107 - "mapa cluster 3"
Cohesion: 0.17
Nodes (15): _is_role_name(), _module_of(), _parse(), Place, T, Mapa del proyecto (docs/PROPUESTA_REGLAS_VERIFICABLES.md §6.2): lo que el…, Textos de un literal ("a", ("a", "b"), [...], {...}) o de una constante ya…, Algo del código que el arnés necesita encontrar: `name` es "modulo:objeto" o un… (+7 more)

### Community 108 - "test_seguridad cluster"
Cohesion: 0.21
Nodes (14): Status, crear_cliente(), Un cliente nuevo (cada llamada es otra persona). Devuelve su `Cliente` HTTP;…, _acciones(), _login(), parametrize, Reglas de privacidad, acceso y permisos (Requisitos.pdf §8)., test_rn013_la_lista_solo_trae_las_propias() (+6 more)

### Community 109 - "package cluster 2"
Cohesion: 0.12
Nodes (16): devDependencies, jsdom, msw, oxlint, @playwright/test, tailwindcss, @tailwindcss/vite, @testing-library/jest-dom (+8 more)

### Community 110 - "types cluster 4"
Cohesion: 0.26
Nodes (11): FindingDrawer(), FindingDrawerProps, useFindingParam(), useIgnoreRule(), Finding, FixKind, FixRequest, FixResponse (+3 more)

### Community 111 - "index cluster"
Cohesion: 0.17
Nodes (10): worker, answer(), ANSWERS, FILES, languageOf(), health, fail(), handlers (+2 more)

### Community 112 - "mapa cluster 4"
Cohesion: 0.25
Nodes (8): _bool_kw(), Column, _kw(), Model, Schema, _unparse(), Call, ClassDef

### Community 113 - "fake cluster"
Cohesion: 0.22
Nodes (14): clamp(), details(), global_score(), _grade(), next_categories(), Random, Métricas SIMULADAS mientras no corren los analizadores reales (Bandit, pytest,…, Primer análisis: valores entre 55 y 92. Siguientes: el anterior con una… (+6 more)

### Community 114 - "AGENTE_REGLAS_SIN_DOCUMENTO cluster"
Cohesion: 0.23
Nodes (15): Reglas de negocio para un repo que no las tiene, Base CRUD (reglas que cumple cualquier sistema), Endpoints /api/projects/{id}/reglas/propuesta y /reglas/confirmar, Ficha de la persona (giro, quién lo usa, si cobra), Detección del giro sin IA por nombres de modelos, campos y rutas, GPT-6 Luna (modelo de la medición sin documento), Bug: mapa.build falla con KeyError si hay app.py y app/, Máximo 25 reglas propuestas, agrupadas por tema (+7 more)

### Community 115 - "types cluster 5"
Cohesion: 0.20
Nodes (13): CELL_STYLE, PermissionMatrixEditor(), Table(), Concordance, MatrixCell, PermissionMatrix, PrepareView, RulesPrecheck (+5 more)

### Community 116 - "Requerimientos cluster"
Cohesion: 0.15
Nodes (14): Requerimientos.md (API de pagos), 4.2 Session signing key from config, not source, 4.1 Payment query must not be injectable, 3.4 Foreign currency (seeded ambiguity), 3.1 Exact amounts to the cent, 3.3 Payments without amount rejected, 3.2 Payments over credit limit need Admin/Finance approval, ESPERADO.md (Inventario demo expected result) (+6 more)

### Community 117 - "ADR-002-sandbox cluster"
Cohesion: 0.16
Nodes (14): Degradación sin sandbox (el análisis no falla), Entorno mínimo sin claves del backend, Fases del sandbox (venv, install, audit, tests, coverage), Instalación fallida como hallazgo DEPS, Sandbox de ejecución del repo analizado, SANDBOX=docker (contenedor desechable uv python3.12, 2 GB, 2 CPU, 512 procesos), SANDBOX=off (venv en backend, sin ejecutar el repo), SANDBOX=wsl (Ubuntu-24.04, aisla entorno pero no disco) (+6 more)

### Community 118 - "github.api cluster"
Cohesion: 0.35
Nodes (8): githubApi, useGithubBranches(), useGithubRepos(), useGithubStatus(), GithubRepoPicker(), GithubBranch, GithubRepo, GithubStatus

### Community 119 - "steps cluster"
Cohesion: 0.27
Nodes (12): prepareQuery(), RulesFlow(), ResultStep(), RulesStepper(), RulePreview, CONFIRM_DOUBT, currentStep(), FLOW_STEPS (+4 more)

### Community 120 - "harness cluster"
Cohesion: 0.27
Nodes (13): approveHarness(), check(), editHarness(), harness(), harnessView(), MAPS, now(), proposeHarness() (+5 more)

### Community 121 - "sandbox cluster 2"
Cohesion: 0.17
Nodes (12): _command(), _load_json(), Path, Salida de wsl.exe / docker. wsl.exe escribe sus propios errores en UTF-16 (sin…, C:\\Users\\ana\\x → /mnt/c/Users/ana/x (las unidades de Windows dentro de WSL)., _read_launcher(), _wsl_path(), parametrize (+4 more)

### Community 122 - "README cluster 2"
Cohesion: 0.18
Nodes (12): AI fix (Gemini line-range edits, 422 ai_fix_invalid), Step 10: business rules verification (pattern + tests), GitHub OAuth login flow, pytest plugin -p ia_voy_reglas (reglas.json), Persistent jobs with heartbeat (SQLite jobs table), Public share links (scrypt password, HMAC token, expiration), Sandbox phases (venv, install, audit, tests, coverage), Demo data seed (python -m app.seed) (+4 more)

### Community 123 - "README cluster 3"
Cohesion: 0.21
Nodes (13): inventario_demo_clave README (answer key), Inventario hand-written rule tests harness (como, crear_producto, comprar, vender), Inventario web UI (index.html), Inventario de la cafeteria README, Inventario API (FastAPI + SQLAlchemy + SQLite, PEPS, Kardex), inventario_demo requirements.txt (FastAPI, SQLAlchemy, httpx, uvicorn), reservas_demo_clave README (answer key), Reservas hand-written rule tests harness (reloj, buzon, como, reservar) (+5 more)

### Community 124 - "test_demos_reglas cluster"
Cohesion: 0.23
Nodes (8): _check(), Demo, _files(), Path, Repos demo de reglas de negocio (seed_data/inventario_demo y…, test_referencia_valida_sin_avisos_y_con_pruebas(), test_sin_reglas_en_el_repo_y_con_su_documento(), test_veredictos_con_pytest()

### Community 125 - "BITACORA_REGLAS_AUTOMATICAS cluster 2"
Cohesion: 0.17
Nodes (13): Duda de confirmación «¿Tu sistema debe cumplir esta regla?» (reglas.CONFIRM_DOUBT), Duda de sí o no con memoria (business_rule_answers, embeddings), Script backend/scripts/medir_preparar.py, Plazos ambiguos como dudas (reglas_importar.TIME_AMBIGUITIES), Segunda pasada de contradicciones (reglas_importar.second_pass), Primera corrida real: reservas-demo con Gemini y el sandbox, Falso positivo del recordatorio RN-012 («un día antes»), Umbral de embeddings para la misma duda (≥ 0,92 misma, ≤ 0,82 distinta) (+5 more)

### Community 126 - "ShareModal cluster"
Cohesion: 0.32
Nodes (8): shareApi, EXPIRY, FORMATS, ShareModal(), ShareModalProps, ExpiryDays, ShareRequest, ShareResponse

### Community 127 - "reglas cluster 2"
Cohesion: 0.23
Nodes (12): Contradiction, marked_contradictions(), Dos reglas que el documento dice de dos formas incompatibles; el equipo decide…, (inicio, fin exclusivo, id) de cada `[[regla]]`. El inicio incluye los…, Los pares marcados con `# CONTRADICCIÓN` cuyas dos reglas siguen en el archivo…, El equipo decide un par: `keep` = a o b (la otra regla se quita del archivo) o…, resolve_contradiction(), _rule_blocks() (+4 more)

### Community 128 - "reglas cluster 3"
Cohesion: 0.20
Nodes (12): linked_in_source(), _mark_ids(), _marks(), _module_marks(), AsyncFunctionDef, expr, FunctionDef, IDs de `pytest.mark.regla("RN-001", …)` / `mark.regla(…)`; [] si la expresión… (+4 more)

### Community 129 - "reglas_pruebas cluster"
Cohesion: 0.18
Nodes (11): install_problem(), La línea más útil del final de un log (el error, no el resumen de pytest)., El aviso de una instalación fallida, con la causa probable…, _tail(), Resultado de una regla en la primera corrida (o en un análisis)., Veredicto por regla de la corrida en el sandbox (reglas.json del plugin), con…, read_run(), RunResult (+3 more)

### Community 130 - "CHANGELOG cluster"
Cohesion: 0.23
Nodes (11): Import rules from a requirements document (Gemini), 5.3 Reminder 'un dia antes' (ambiguous), Ambiguous deadline detection (un dia antes, dias habiles), cita_verificada (verbatim quote check), El documento manda (Corregir con IA changes code, not rule), Preparar todo (server-side rule test preparation), Prueba de fuerza (targeted mutation testing), Automatic rule extraction during analysis (reglas_auto.py) (+3 more)

### Community 131 - "ComparePage cluster"
Cohesion: 0.26
Nodes (7): useAnalyses(), useDiff(), ComparePage(), METRICS, AnalysisOption, DiffRequest, DiffResponse

### Community 132 - "CodeEditor cluster"
Cohesion: 0.27
Nodes (10): CodeDiff(), CodeEditor(), CodeEditorInstance, CodeEditorProps, OPTIONS, defineEditorThemes(), paletteColor(), useEditorTheme() (+2 more)

### Community 133 - "RulesApprovalTable cluster"
Cohesion: 0.24
Nodes (11): RULES_FILENAME, approval(), Filter, FILTERS, KIND_LABEL, norm(), Row(), RulesApprovalTable() (+3 more)

### Community 134 - "index cluster 2"
Cohesion: 0.18
Nodes (6): frontend/index.html (punto de entrada SPA), Script de tema oscuro antes del primer pintado (iavoy-theme), Favicon IA voy (logo degradado violeta-magenta), Frontend README (plantilla React + TypeScript + Vite), Plantilla Vite + React + TypeScript con Oxlint, toggleTheme()

### Community 135 - "mapa cluster 5"
Cohesion: 0.25
Nodes (6): _join(), _normalize(), Une prefijos y rutas de endpoint: ("/api", "/productos", "") → "/api/productos"., Parámetros al estilo de FastAPI: Flask `<int:id>` y Django `<int:pk>` → `{id}`…, (módulo, variable) → (prefijo completo, dependencias heredadas)., _str()

### Community 136 - "sandbox cluster 3"
Cohesion: 0.31
Nodes (4): PhaseResult, Un sandbox en marcha para un análisis. `wait(fase)` espera a que esa fase…, Matar el proceso de Windows (wsl.exe / docker CLI) no detiene lo que corre…, SandboxRun

### Community 137 - "reglas_concordancia cluster"
Cohesion: 0.24
Nodes (10): build(), confidence(), Item, outcome(), Casos de control y concordancia (docs/PLAN_REGLAS_AUTOMATICO.md, paso 6). El…, Si el resultado del análisis coincide con lo que el equipo sabe de la regla., Solidez del resultado: la del nivel de verificación, ajustada por dos…, `rules` = (id, título) en orden; `results` = regla → (estado, nivel) del último… (+2 more)

### Community 138 - "useApplyFix cluster"
Cohesion: 0.29
Nodes (9): Failed, FileResult, Fixed, inPool(), isFailed(), isFixed(), useApplyFix(), applyPatches() (+1 more)

### Community 139 - "prepare cluster"
Cohesion: 0.31
Nodes (10): flow(), fresh(), Job, jobs, out(), prepareView(), startPrepare(), STEPS (+2 more)

### Community 140 - "ia_voy_prototipo cluster"
Cohesion: 0.29
Nodes (9): IA voy · Prototipo HTML, globalSearch(), go(), nav(), openShare(), PAGES (registro de pantallas del prototipo), render(), startJob() (+1 more)

### Community 141 - "pipeline cluster 2"
Cohesion: 0.31
Nodes (9): audit_findings(), bandit_summary(), _normalize(), _package_line(), Línea del archivo de dependencias que menciona el paquete (1 si no aparece: es…, Analizadores de Seguridad: Bandit (real, sobre archivos) y los hallazgos de…, test_bandit_detecta_patrones_inseguros(), test_bandit_sin_python_no_corre() (+1 more)

### Community 142 - "test_reglas_preparar cluster 2"
Cohesion: 0.31
Nodes (8): esperar(), pasos(), fixture, «Preparar todo» en el servidor (app.projects.preparar): corre sin la pestaña…, rid(), test_aprueba_las_reglas_sin_dudas_y_se_detiene_donde_falta_la_ia(), test_el_resultado_se_ve_despues_de_reiniciar_el_servidor(), test_sin_reglas_se_detiene_en_el_primer_paso()

### Community 143 - "ADR-004-pruebas-generadas cluster"
Cohesion: 0.29
Nodes (10): ADR-004 · Pruebas generadas por IA para reglas de negocio, Solo cuentan las pruebas aprobadas, Arnés del proyecto (tests/_ia_voy_reglas/conftest.py), Exportar zip de reglas, arnés y pruebas aprobadas, La IA escribe la prueba; la prueba decide, Matriz de permisos marcada por el equipo, No implementada decidida con el mapa ast, Prueba de fuerza (mutación dirigida, sin IA) (+2 more)

### Community 144 - "CRITERIOS_DE_ANALISIS cluster"
Cohesion: 0.38
Nodes (10): Criterios de análisis: Seguridad, QA y Buenas Prácticas, Bandit (patrones inseguros en el código), Fórmula de calificación ponderada (Seguridad 50 %, Testing 30 %, Prácticas 20 %), Archivo .ia_voy.toml (pesos, umbrales, reglas ignoradas, rutas excluidas), Nota de reglas de negocio (neg, 0 % por defecto), Penalización escalada por cada 1000 líneas, pip-audit (dependencias vulnerables, en el sandbox), pytest + coverage (Testing = cobertura − 5 × fallos) (+2 more)

### Community 145 - "package cluster 3"
Cohesion: 0.20
Nodes (10): dependencies, clsx, monaco-editor, @monaco-editor/react, react, react-dom, react-router, tailwind-merge (+2 more)

### Community 146 - "mockServiceWorker cluster"
Cohesion: 0.36
Nodes (8): activeClientIds, getResponse(), handleRequest(), IS_MOCKED_RESPONSE, resolveMainClient(), respondWithMock(), sendToClient(), serializeRequest()

### Community 147 - "PublicReportPage cluster"
Cohesion: 0.29
Nodes (5): publicApi, expiryText(), PublicReportPage(), PublicReport, UnlockResponse

### Community 148 - "useToast cluster"
Cohesion: 0.20
Nodes (7): Theme, ThemeState, useTheme, ToastOptions, ToastState, useToastStore, zustand

### Community 149 - "common cluster"
Cohesion: 0.20
Nodes (9): CATEGORIES, Category, RepoStatus, Scores, ScoreTone, SEVERITIES, Severity, Thresholds (+1 more)

### Community 150 - "reglas_pruebas cluster 2"
Cohesion: 0.31
Nodes (9): code_hash(), analysis_inputs(), overlay(), Qué se sabe de una prueba que corrió y nadie aprobó (no cuenta en el análisis…, Archivos sobre la copia del repo: el arnés y las pruebas (ruta → código)., Lo que el análisis usa de las pruebas aprobadas en la app (app.analysis.jobs y…, unapproved_note(), test_una_prueba_rota_sin_aprobar_dice_que_se_escribe_de_nuevo() (+1 more)

### Community 151 - "generar_requerimientos_inventario cluster"
Cohesion: 0.36
Nodes (7): documento(), generar(), _parrafo(), Path, Genera seed_data/inventario_demo/docs/Requerimientos.docx…, _run(), _tabla()

### Community 152 - "reporte-final cluster"
Cohesion: 0.33
Nodes (9): ADR-002 · Sandbox WSL2 o Docker, QA manual con backend real, Backend simulado con MSW en e2e, Reporte final de calidad, CI en cada Pull Request (.github/workflows/ci.yml), Suites automatizadas (pytest 195, Vitest 22, Playwright 8), Prueba del sandbox con Docker, Matriz de trazabilidad (+1 more)

### Community 153 - "demos cluster"
Cohesion: 0.39
Nodes (7): clean(), combined(), key(), Path, Los repos demo de reglas de negocio con su clave de respuestas.…, El repo como se publica, sin la clave., El demo con su clave encima (referencia/, tests/reglas/ y pytest.ini), en una…

### Community 154 - "package cluster 4"
Cohesion: 0.25
Nodes (8): scripts, build, dev, lint, preview, test, test:e2e, test:watch

### Community 155 - "ia_voy_fuerza cluster"
Cohesion: 0.43
Nodes (6): main(), Path, _pytest(), Ejecutor de la prueba de fuerza de IA voy (app.projects.reglas_fuerza,…, run(), test_la_prueba_de_fuerza_acepta_varias_pruebas_por_regla()

### Community 156 - "test_procesador cluster"
Cohesion: 0.48
Nodes (4): procesar(), test_cobra_pago_valido(), test_rechaza_sin_monto(), test_rn004_pago_sobre_el_limite_requiere_autorizador_valido()

### Community 157 - "generar_requisitos_reservas cluster"
Cohesion: 0.43
Nodes (6): documento(), generar(), _paginas(), Path, Genera seed_data/reservas_demo/docs/Requisitos.pdf…, _texto_pdf()

### Community 160 - "sandbox cluster 4"
Cohesion: 0.33
Nodes (6): _available(), None si el sandbox configurado se puede usar; si no, el motivo., (sandbox en marcha, None) o (None, motivo) si está apagado o no disponible:…, start(), test_apagado_no_arranca(), test_no_disponible_avisa()

### Community 162 - ".oxlintrc cluster"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 163 - "score cluster"
Cohesion: 0.40
Nodes (3): calcScore(), DEFAULT_WEIGHTS, usesNeg()

### Community 164 - "store cluster 2"
Cohesion: 0.40
Nodes (4): fix_kind_of(), Inserta hallazgos con su fragmento de código (±2 líneas) tomado de la copia de…, Cómo se corrige el hallazgo: "auto" (Ruff, versión de pip-audit), "ia" (el LLM…, test_cada_hallazgo_sabe_como_se_corrige()

### Community 167 - "ws cluster"
Cohesion: 0.50
Nodes (4): openSocket(), SocketOptions, WS_URL, wsBase()

### Community 168 - "severities cluster"
Cohesion: 0.40
Nodes (3): ORDER, SEV, SeverityMeta

## Ambiguous Edges - Review These
- `backend/README.md` → `Findings always in Spanish (app/analyses/mensajes.py)`  [AMBIGUOUS]
  CHANGELOG.md · relation: conceptually_related_to
- `Import rules from a requirements document (Gemini)` → `Automatic rule extraction during analysis (reglas_auto.py)`  [AMBIGUOUS]
  CHANGELOG.md · relation: conceptually_related_to
- `La IA escribe la prueba; la prueba decide` → `Fuera de alcance (Planeación v3: mutmut, boilerplates IA, PDF/A)`  [AMBIGUOUS]
  docs/qa/trazabilidad.md · relation: conceptually_related_to
- `Prueba de fuerza (mutación dirigida, sin IA)` → `Fuera de alcance (Planeación v3: mutmut, boilerplates IA, PDF/A)`  [AMBIGUOUS]
  docs/qa/trazabilidad.md · relation: conceptually_related_to

## Knowledge Gaps
- **318 isolated node(s):** `TimeUse`, `Service`, `ia-voy-backend`, `PERMISOS`, `SECCIONES` (+313 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1372 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `backend/README.md` and `Findings always in Spanish (app/analyses/mensajes.py)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Import rules from a requirements document (Gemini)` and `Automatic rule extraction during analysis (reglas_auto.py)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `La IA escribe la prueba; la prueba decide` and `Fuera de alcance (Planeación v3: mutmut, boilerplates IA, PDF/A)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Prueba de fuerza (mutación dirigida, sin IA)` and `Fuera de alcance (Planeación v3: mutmut, boilerplates IA, PDF/A)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **Why does `IA voy · Prototipo HTML` connect `ia_voy_prototipo cluster` to `catalogo-reglas cluster`, `informe-tecnico cluster`, `index cluster 2`?**
  _High betweenness centrality (0.278) - this node is a cross-community bridge._
- **Why does `toggleTheme()` connect `index cluster 2` to `ia_voy_prototipo cluster`?**
  _High betweenness centrality (0.276) - this node is a cross-community bridge._
- **Are the 68 inferred relationships involving `Settings` (e.g. with `Workspace` and `clone()`) actually correct?**
  _`Settings` has 68 INFERRED edges - model-reasoned connections that need verification._