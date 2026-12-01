# Reglas de negocio para un repo que no las tiene

Estado: construido en la rama `sprint-10` (los 10 pasos de §6, también el camino externo de §5.9); falta medirlo con un repo
nuevo y con una persona. Continúa a
[PLAN_REGLAS_AUTOMATICO.md](PLAN_REGLAS_AUTOMATICO.md) y cierra el hueco de
[GUIA_REGLAS_DE_NEGOCIO.md](GUIA_REGLAS_DE_NEGOCIO.md) §4 («No hay documento de requisitos»).

Contenido:

1. [La idea en pocas palabras](#1-la-idea-en-pocas-palabras)
2. [Lo que ve la persona](#2-lo-que-ve-la-persona) (pensado para quien casi no usa una computadora)
3. [Huecos de la versión 1 y cómo se cierran](#3-huecos-de-la-versión-1-y-cómo-se-cierran)
4. [Cómo encaja en el flujo de IA voy](#4-cómo-encaja-en-el-flujo-de-ia-voy)
5. [Instrucciones para el agente](#5-instrucciones-para-el-agente) (cualquier IA puede seguirlas)
6. [Plan de trabajo y estado](#6-plan-de-trabajo-y-estado)
7. [Resultados medidos](#7-resultados-medidos-gpt-6-luna-29112026)
8. [Límites](#8-límites)

---

## 1. La idea en pocas palabras

Casi ningún repo trae su documento de requisitos. Sin él, IA voy no tiene reglas que comprobar.

Lo que sí sabemos: **todos son sistemas CRUD.** Sirven para dar de alta, consultar, cambiar y dar de baja registros. Lo
único que cambia es **a qué se dedica el sistema**: citas, inventario, ventas, escuela…

Entonces IA voy **propone** las reglas con tres piezas:

| Pieza | Qué es | Ejemplo |
|---|---|---|
| **Base CRUD** | Lo que cumple cualquier sistema | «No se guarda un cliente sin nombre» |
| **Paquete del giro** | Lo que cumple casi todo sistema de ese giro | Citas: «Un terapeuta no tiene dos citas a la misma hora» |
| **Lo que dice la persona** | Tres toques para confirmar el giro, quién lo usa y si cobra dinero | «Sí, es de citas; lo usan clientes y recepción; sí cobra» |

Ninguna regla propuesta se comprueba hasta que **una persona dice «Sí, mi sistema debe cumplir esto»**.

---

## 2. Lo que ve la persona

Pensado para alguien que casi no usa una computadora. Puede hacerlo todo con botones grandes, sin escribir nada.

**Paso 1 · Analizar.** Pega el enlace del repo y toca **Analizar**, igual que hoy. Nada nuevo.

**Paso 2 · Confirmar el giro.** Si el repo no trae reglas, al terminar aparece una tarjeta:

> **Tu proyecto no trae reglas. Te propongo unas.**
>
> Creo que tu sistema es de: **📅 Citas y reservas**
>
> [ **Sí, es eso** ]  [ No, es de otra cosa ]

«No, es de otra cosa» muestra los giros en botones con dibujo (📅 Citas, 📦 Inventario, 🛒 Ventas, 💳 Cobros,
🎓 Escuela, 🩺 Salud, 👥 Personal, 🔑 Préstamos, 🛠️ Soporte, 🎟️ Eventos, 🚚 Envíos, 💰 Gastos, ❓ Otro). Se puede
escoger más de uno.

**Paso 3 · Dos preguntas más**, cada una con su respuesta ya marcada:

> **¿Quién usa el sistema?** ☑ Clientes ☑ Recepción ☑ Administración  [ Correcto ]
>
> **¿El sistema cobra dinero?** [ Sí ]  [ No ]

**Paso 4 · Revisar las reglas propuestas**, agrupadas por tema y en una línea cada una:

> **Citas · 6 reglas**
> ✓ Un terapeuta no tiene dos citas a la misma hora
> ✓ Solo se reserva en horario de atención
> …
> [ **Sí, todas aplican** ]  [ Ver una por una ]

«Ver una por una» muestra cada regla con **Sí, aplica** y **No aplica, quitarla**. Si una regla trae un número que nadie
dio, sale como pregunta de sí o no, como las dudas de hoy: «¿Se reserva con al menos 2 horas de anticipación?».

**Paso 5 · Preparar todo.** El botón de siempre. Comprueba solo las reglas que dijeron «Sí».

Reglas de pantalla para que nadie se pierda:

- Nunca se muestra Markdown, TOML ni nombres de archivos. Solo frases.
- Cada pantalla tiene un botón principal grande. Lo demás es secundario.
- Siempre se puede salir y seguir después: lo contestado se guarda.
- Si la persona quiere agregar algo («nunca se debe vender sin factura»), usa **«Escribe una regla con tus palabras»**,
  que ya existe.

---

## 3. Huecos de la versión 1 y cómo se cierran

Revisé la versión 1 contra el código actual, una pieza a la vez. Esto se encontró:

| # | Hueco | Dónde se nota | Cómo se cierra |
|---|---|---|---|
| 1 | El agente escribía `docs/Requisitos_propuestos.md` **dentro del repo**: alguien tenía que hacer commit | Quien no sabe Git no puede | El agente corre **dentro de IA voy** y guarda las reglas en el proyecto, como hoy se guardan las importadas (`RulesStore.save_upload`). El archivo en el repo queda solo como camino para gente técnica (§5.9) |
| 2 | «Preparar todo» **aprueba sola** toda regla en borrador sin dudas (`preparar.py`, paso 1) | Las reglas propuestas se comprobarían sin que nadie las viera | Cada regla propuesta entra con una duda fija: «¿Tu sistema debe cumplir esta regla?». Con una duda abierta no se aprueba sola. Esa duda la pone **el programa**, no la IA, para que nunca falte |
| 3 | Contestar **«No»** a una duda hoy solo agrega una nota a la descripción (`reglas_respuestas.with_note`) | La regla que «no aplica» seguiría ahí | Para la duda de confirmación, «No» **quita la regla**. La respuesta se guarda en la memoria del proyecto: si se vuelve a proponer, no regresa |
| 4 | La v1 pedía revisar hasta **40 reglas** | Nadie contesta 40 preguntas, menos quien no usa computadora | Máximo **25** reglas, agrupadas por tema con **«Sí, todas aplican»** |
| 5 | La v1 ponía `origen = "propuesto"` en el TOML | El validador rechaza campos que no conoce (`reglas.V2_FIELDS`): el archivo dejaría de ser válido | Agregar `origen` a `V2_FIELDS` con un solo valor permitido: `"propuesta"` |
| 6 | Documento Markdown → importador → reglas: **una vuelta de más** | El importador puede juntar o partir reglas y perder las preguntas o el origen | Dentro de la app el agente responde en el **mismo JSON que ya usa el importador** y se arma el TOML con `build_toml`. El documento legible ya existe: «Documento para presentar» (`reglas_documento.py`) |
| 7 | La v1 decía que la cita comprobada no contara para aprobar sola | Con el hueco 2 cerrado ya no hace falta: ninguna propuesta se aprueba sin la persona | Se quita esa regla especial. Menos casos raros |
| 8 | La ficha tenía 5 preguntas con **texto libre** | Escribir es lo más difícil para esta gente | Quedan 3 preguntas con botones (giro, quién lo usa, si cobra). Los números del negocio salen como preguntas de sí o no en cada regla. Lo demás va por «Escribe una regla con tus palabras» |
| 9 | El agente tenía que «recorrer el repo» por su cuenta | Lento, caro y distinto cada vez | Ya existe el **mapa del proyecto** (`analyses/mapa.py`): entidades, campos, roles, rutas e integraciones, sin IA. Es la entrada del agente |
| 10 | El mapa marca campos `required` y `unique` **porque el código lo dice** | Copiarlo sería la regla circular (§5.1) | Del mapa solo se toman **nombres**. Que un campo se llame `email` o `sku` sugiere que no se repite; que el código ya lo valide no cuenta |
| 11 | Repos que no usan FastAPI, Flask ni Django | El arnés no arranca: proponer reglas sería trabajo que nadie puede comprobar | Si el mapa no reconoce el framework, no se propone nada y se dice en una línea |
| 12 | Si después el repo **sí trae** su documento o su TOML | El TOML del repo ya gana solo. El documento no se importaría, porque el proyecto ya tiene reglas guardadas | Aviso en Configuración: «Tu repositorio ahora trae Requisitos.pdf. ¿Usarlo en lugar de las reglas propuestas?» |
| 13 | Cambiar de giro después de contestar | Se perderían las respuestas | Se vuelve a proponer, y la memoria de respuestas contesta sola lo ya contestado |
| 14 | Una regla propuesta que «no se cumple» decía «el documento manda» | Esa frase no tiene sentido sin documento | Desde que la persona dijo «Sí, aplica», la regla es del equipo. El mensaje cambia a «Tú confirmaste esta regla: el código tiene que seguirla» y «Corregir con IA» funciona igual |
| 15 | El paquete y lo que dice la persona pueden chocar | Saldría como contradicción y habría que decidir | El agente quita la regla del paquete antes de entregar. La persona manda |

---

## 4. Cómo encaja en el flujo de IA voy

Hoy, al analizar (`projects/reglas_auto.py`):

```
¿El repo trae reglas_negocio.toml?        sí → se usa ese
¿El proyecto ya tiene reglas guardadas?    sí → se usan esas
¿El repo trae un PDF o Word de requisitos? sí → la IA saca las reglas y las guarda
                                           no → no pasa nada   ← el hueco
```

Con este plan, la última línea cambia:

```
                                           no → ¿el mapa reconoce FastAPI, Flask o Django?
                                                  no → «No puedo comprobar reglas en este proyecto todavía»
                                                  sí → el agente propone reglas (§5) y se guardan en borrador,
                                                       cada una con su pregunta de confirmación
```

Lo que **no** cambia y se reutiliza tal cual:

| Pieza que ya existe | Para qué sirve aquí |
|---|---|
| `mapa.py` | Entrada del agente: nombres de entidades, campos, roles, rutas, integraciones |
| `reglas_importar.build_toml` | Arma el TOML con las reglas del agente |
| `reglas_importar.add_time_doubts` | Agrega las dudas de hora y fecha |
| Dudas de sí o no y `business_rule_answers` | Confirmaciones y números; la respuesta se recuerda |
| `RulesStore.save_upload` | Guarda las reglas en el proyecto, sin tocar el repo |
| «Preparar todo» (`preparar.py`) | Comprueba las reglas confirmadas, sin cambios |
| «Documento para presentar» | Versión para leer o imprimir |
| «Escribe una regla con tus palabras» | Lo que la persona quiera agregar |
| Cadena de IA (`assistant/llm.py`: OpenAI, Gemini, Groq) | La misma que usa el importador |

---

## 5. Instrucciones para el agente

Esta sección es el **prompt**. Se le pasa completa a cualquier agente: el de IA voy o uno externo (Claude, GPT,
Gemini…). No necesita conocer IA voy.

### 5.0 Tu tarea

Eres el redactor de requisitos de un proyecto que no tiene documento de requisitos. Escribe **lo que el sistema debería
cumplir**, no lo que el código hace. Escribe en español y en palabras del negocio. Recibes:

- **El mapa del proyecto:** entidades con sus campos, roles, rutas e integraciones (correo, pagos…). Si no te dan el
  mapa, arma uno igual leyendo el código (§5.3).
- **La ficha** (puede venir sin confirmar): giro o giros, roles, si cobra dinero.
- **Este documento** (base CRUD y paquetes).

### 5.1 La regla más importante: no copies el código

Tus reglas se van a comprobar **contra este mismo código**. Si las sacas de lo que el código hace, todas se cumplen y el
análisis no sirve.

| El código te da | El código **no** te da |
|---|---|
| Nombres: entidades, campos, roles, estados, rutas | Si un valor es correcto |
| Qué existe: hay pagos, hay correos, hay fechas | Si un límite está bien («máximo 3») |
| El giro | Si falta una validación (que no esté no quiere decir que no haga falta) |

- **Nunca** escribas una regla porque el código la implementa. Escríbela porque está en la base CRUD (§5.4), en el
  paquete del giro (§5.5) o en la ficha.
- Que el código marque un campo como obligatorio o único **no cuenta**. Decide por el significado del campo.
- Si el código trae un número del negocio (un límite, un porcentaje, un plazo), **no lo adoptes sin preguntar**.
  Escribe la regla con ese número y una pregunta (§5.6).
- Si el código hace algo que la norma del giro prohíbe (deja el stock en negativo), **escribe la norma**. Que el código
  no la cumpla es justo lo que el análisis tiene que encontrar.
- No uses las pruebas del repo para decidir reglas.

### 5.2 Cuándo no hacer nada

Detente y dilo en una línea si encuentras:

1. Un `reglas_negocio.toml` en la raíz.
2. Un PDF o Word de requisitos.
3. Un framework que no sea FastAPI, Flask o Django: «No se pueden comprobar reglas en este proyecto todavía».

### 5.3 Qué tomar del mapa (solo nombres)

- **Entidades principales:** las que la gente crea y cambia (cita, producto, pedido). Deja fuera las de catálogo fijo
  (país, moneda) y las técnicas (sesión, migración). Quédate con **3 a 6**.
- **Campos** de cada una: cuál identifica (correo, SKU, folio), cuál es dinero, cuál es fecha, cuál es estado.
- **Estados** si los hay (pendiente, confirmada, cancelada).
- **Roles** y si hay inicio de sesión propio.
- **Relaciones:** de quién depende cada entidad (una cita es de un cliente y de un profesional).
- **Integraciones:** correo, SMS, pagos, archivos.
- **Rutas** por entidad: qué operaciones (crear, ver, cambiar, borrar) existen. Sin ruta para borrar, no hay reglas de
  borrar.

### 5.4 Base CRUD (vale para cualquier sistema)

Aplícala a cada entidad principal. Escribe solo lo que tenga sentido para esa entidad. Entre paréntesis va el **tipo**
(el que usa IA voy para escoger la prueba) y la **gravedad**.

**Dar de alta**

- No se guarda sin sus datos obligatorios; nombra cuáles (datos · media).
- Lo que identifica en el negocio no se repite: correo, SKU, folio, matrícula (datos · media).
- Los números están en su rango: precio > 0, cantidad ≥ 1, porcentaje de 0 a 100 (datos · media; alta si es dinero).
- Las fechas tienen sentido: el inicio va antes del fin, y una reservación no queda en el pasado (datos · media).
- No se puede apuntar a algo que no existe, como una cita de un cliente inexistente (datos · media).
- Lo nuevo empieza en su estado inicial (flujo · media).

**Consultar**

- Cada quien ve solo lo suyo; lo ajeno responde como si no existiera (404) (permisos · alta).
- Sin sesión no se ve nada privado (permisos · alta).
- Lo dado de baja no sale en las listas normales (datos · baja).

**Cambiar**

- Al cambiar se revisan las mismas reglas que al dar de alta (datos · media).
- No cambian los datos fijos: identificador, dueño, fecha de alta, folio (datos · media).
- Solo se pasa de un estado a otro permitido; una cancelada no vuelve a confirmada (flujo · media).
- Solo cambia el dueño o un rol con permiso (permisos · alta).

**Dar de baja**

- No se borra lo que otros registros usan (un producto con ventas); se desactiva (datos · media).
- Solo da de baja el dueño o un rol con permiso (permisos · alta).
- Lo que tiene que ver con dinero no se borra: se cancela y el registro queda (flujo · alta).

**Todo el sistema**

- Cada rol hace solo lo que le toca: una regla por acción delicada (permisos · alta).
- Los cambios de dinero, permisos o datos personales dejan registro de quién, cuándo y qué (auditoria · alta).
- Si hay inicio de sesión propio: la contraseña nunca se devuelve en una respuesta (permisos · alta), y tras
  [3] intentos fallidos la cuenta se bloquea [15 minutos] (permisos · alta).

### 5.5 Paquetes por giro

Toma solo las reglas de cosas que **existen** en el mapa. Un número entre corchetes `[ ]` es de ejemplo: si la ficha no
lo dio, la regla lleva pregunta (§5.6).

**📅 Citas y reservas** (spa, consultorio, canchas, salas)
- Un recurso (persona, sala, cancha) no tiene dos reservas que se empalmen, ni en parte.
- Un cliente no tiene dos reservas que se empalmen.
- Solo se reserva en horario de atención, y la reserva completa cabe en él.
- Se reserva con al menos [2 h] de anticipación.
- Un cliente tiene como máximo [3] reservas activas.
- Cancelar con [24 h] o más no tiene cargo; con menos, se aplica el cargo.
- Una reserva que ya empezó o pasó no se cancela ni se cambia.
- Al reservar y al cancelar se avisa al cliente (integracion).

**📦 Inventario y almacén**
- El stock nunca baja de 0; una salida mayor al stock se rechaza.
- Cada entrada o salida queda registrada con quién, cuándo, cuánto y por qué (auditoria).
- El stock es la suma de entradas menos salidas (calculo).
- Hay alerta cuando el stock baja del mínimo de su producto.
- Un producto con movimientos no se borra: se desactiva.
- El costo y el precio son mayores a 0.

**🛒 Ventas y pedidos**
- No se vende más de lo que hay.
- El total es la suma de cantidad × precio de cada línea, más impuestos [16 %], menos descuentos (calculo).
- El precio de una venta queda fijo aunque luego cambie el precio del producto.
- Un pedido va de creado → pagado → enviado → entregado; se cancela solo antes de enviarse.
- Un descuento no deja el total en negativo ni pasa de [50 %].
- Cancelar un pedido regresa las existencias.

**💳 Cobros y facturas**
- Un pago no se registra dos veces (mismo folio o referencia).
- Un reembolso no pasa de lo pagado.
- Los montos llevan 2 decimales y se redondean siempre igual (calculo).
- Una factura emitida no se cambia: se cancela y se hace otra.
- Un pago mayor a [límite] necesita autorización.
- Todo movimiento de dinero deja registro (auditoria).

**🎓 Escuela y cursos**
- Un alumno no se inscribe dos veces al mismo grupo.
- Un grupo no pasa de su cupo [30].
- Las calificaciones van de [0 a 10]; el promedio se calcula siempre igual (calculo).
- Solo el profesor del grupo pone o cambia calificaciones, y cada cambio queda registrado.
- No se inscribe a un curso sin sus requisitos previos.
- Un alumno ve solo sus calificaciones.

**🩺 Salud y clínicas**
- Un paciente ve solo su expediente; el personal, solo el de sus pacientes (alta).
- Toda consulta o cambio al expediente queda registrado (auditoria).
- Una nota médica firmada no se cambia: se agrega otra.
- Las reglas de 📅 Citas aplican a las consultas.
- No se receta un medicamento marcado como alergia del paciente.

**👥 Personal y asistencia**
- Un empleado no tiene dos entradas sin su salida.
- Las vacaciones pedidas no pasan de los días que tiene.
- El pago se calcula con los días u horas trabajados (calculo).
- Solo su jefe o Recursos Humanos aprueba permisos y vacaciones.
- El salario y los datos personales solo los ven Recursos Humanos y el propio empleado (alta).

**🔑 Préstamos y rentas** (biblioteca, equipo, vehículos, inmuebles)
- Algo prestado no se presta a otra persona hasta que se devuelve.
- Un usuario tiene como máximo [3] préstamos activos.
- Cada día de retraso genera una multa de [monto] (calculo).
- Quien debe algo no pide más préstamos.
- Las rentas de un mismo bien no se empalman en fechas.

**🛠️ Soporte y solicitudes**
- Un ticket va de abierto → en proceso → resuelto → cerrado; uno cerrado se reabre solo dentro de [7 días].
- Solo se asigna a personal del área que corresponde.
- El cliente ve solo sus tickets.
- Cada cambio de estado queda registrado con quién y cuándo (auditoria).
- Se avisa al cliente cuando cambia el estado (integracion).

**🎟️ Eventos y boletos**
- No se venden más boletos que el cupo.
- Un asiento no se vende dos veces.
- Un boleto sirve para entrar una sola vez.
- Después del evento no se vende ni se reembolsa.

**🚚 Envíos**
- Un envío va de registrado → recolectado → en camino → entregado.
- El costo se calcula por peso o distancia según la tarifa (calculo).
- Un envío entregado no cambia de destino.
- El destinatario consulta su envío solo con su número de guía.

**💰 Gastos y presupuestos**
- Un gasto que pasa el presupuesto de su categoría genera aviso.
- El saldo es la suma de ingresos menos gastos (calculo).
- Cada usuario ve solo sus cuentas.
- Un movimiento no se borra sin dejar registro.

**❓ Otro giro.** Arma un paquete de 5 a 8 reglas respondiendo: ¿qué es limitado (cupo, stock, horario)? ¿Qué no se
puede repetir? ¿Por qué estados pasa? ¿Qué se calcula? ¿Qué es privado de cada usuario?

### 5.6 Preguntas cuando falta un dato

Escribe la regla con el valor de ejemplo y una pregunta de **sí o no** que diga qué cambia con cada respuesta:

> ¿Se reserva con al menos 2 horas de anticipación? (Sí = a 1 h se rechaza; No = hay que poner el plazo correcto)

> ¿Con 24 horas justas tampoco hay cargo? (Sí = a las 24 h no se cobra; No = a las 24 h ya se cobra)

Nunca preguntes «¿cuál es…?» ni «¿qué dato…?». **No** escribas la pregunta «¿Tu sistema debe cumplir esta regla?»: esa
la agrega el programa a todas.

### 5.7 Qué no entra

- Requisitos técnicos sin regla de negocio («usar PostgreSQL», «responder en menos de 1 s»).
- Reglas de cosas que el mapa no tiene (si no hay pagos, no hay reglas de pagos).
- Reglas compuestas: «SKU y nombre no se repiten» son **dos** reglas.
- Reglas repetidas entre la base CRUD y el paquete: deja la más precisa.
- Reglas del paquete que choquen con la ficha: gana la ficha, quita la del paquete.
- Lo que hace una persona y no el sistema («recepción llama a quien no vino»): no lo propongas. Si la ficha lo pide,
  va con tipo `proceso`.

**Máximo 25 reglas.** Si salen más, quédate en este orden con: gravedad alta, luego las de la entidad más importante,
luego las del paquete sobre las de la base CRUD.

### 5.8 Qué entregas (agente dentro de IA voy)

JSON con el **mismo esquema del importador** (`reglas_importar`), más `origen` y `tema` en cada regla:

```json
{
  "giro": ["citas"],
  "reglas": [
    {
      "titulo": "Un terapeuta no tiene dos citas que se empalmen",
      "descripcion": "No se agenda a un profesional en dos citas cuyo horario se empalme, aunque sea en parte.",
      "severidad": "alta",
      "tipo": "datos",
      "tema": "Citas",
      "origen": "paquete",
      "fuente": "Propuesta · Paquete Citas",
      "escenarios": [
        {"dado": "una cita de 10:00 a 11:00 con Laura", "cuando": "otro cliente pide a Laura a las 10:30", "entonces": "se rechaza"}
      ],
      "dudas": []
    }
  ],
  "omitidas": []
}
```

- `origen`: `"crud"` o `"paquete"`. Nunca `"codigo"`. (El programa lo cambia a `"propuesta"` al guardar.)
- `tema`: la entidad, en español y en plural (Citas, Productos). Agrupa las reglas en la pantalla.
- `fuente`: la pone el programa («Propuesta · Base CRUD» o «Propuesta · Giro del sistema»).
- `escenarios`: 1 o 2, con datos concretos y pequeños; prueba el caso que la regla prohíbe.
- Sin `cita`: no hay documento del cual citar.

### 5.9 Qué entregas (agente externo, para gente técnica)

Si corres fuera de IA voy y alguien va a hacer commit, escribe **`docs/Requisitos_propuestos.md`** con esta forma.
IA voy lo trata como propuesta: a **todas** sus reglas les pone la pregunta de confirmación. Lo lee **sin IA**, línea por
línea, así que respeta las etiquetas (`Ejemplo:`, `Origen:`, `Tipo:`, `Pregunta:`) y los niveles de título.

```markdown
# Requisitos propuestos · <nombre del proyecto>

> Propuesto por un agente de IA porque el repo no traía requisitos. Hay que confirmarlo.
> Giro: <giro(s)>

## 1. <Tema 1>

### 1.1 <Título corto afirmativo>
<La regla en una sola oración, con sus números.>
Ejemplo: dado <cómo está el sistema>, cuando <pasa algo>, entonces <qué debe ocurrir>.
Origen: Base CRUD | Paquete <giro>
Tipo: datos | flujo | calculo | permisos | auditoria | integracion · Gravedad: alta | media | baja
Pregunta: ¿…? (Sí = …; No = …)        ← solo si falta un dato

## 2. <Tema 2>
…
```

No pongas nombres de personas ni correos.

Cómo lo usa IA voy (`reglas_propuestas.from_markdown`): `## Tema` → `tema`; `### Título` → una regla; el texto sin etiqueta
→ `descripcion`; `Ejemplo: dado …, cuando …, entonces …` → escenario (hasta 2); `Origen` → `fuente` («Propuesta · Base
CRUD» o «Propuesta · Giro del sistema»); `Pregunta` → duda, después de la de confirmación. Sin `Gravedad`, permisos y
auditoría son alta y lo demás media; sin `Tipo`, la regla queda sin tipo. Las de tipo `proceso` no entran. Máximo 25. La
línea `Giro:` se toma como **confirmada** (la escribió quien preparó el documento): la tarjeta no vuelve a preguntar el
giro, que volvería a proponer con la IA y tiraría estas reglas; «¿Me equivoqué de giro? Cambiarlo» sigue ahí.

### 5.10 Revisa antes de entregar

- [ ] Ninguna regla existe solo porque el código la hace.
- [ ] Cada número que salió del código tiene su pregunta.
- [ ] Cada regla tiene un ejemplo con datos concretos.
- [ ] Cada regla comprueba una sola cosa.
- [ ] No hay reglas de cosas que el mapa no tiene.
- [ ] Si hay más de un rol, están «ver solo lo suyo» y los permisos por rol.
- [ ] Cada regla de dinero es de gravedad alta y su ejemplo trae números.
- [ ] Nada choca con la ficha.
- [ ] 25 reglas o menos, cada una con `tema` y `origen`.

---

## 6. Plan de trabajo y estado

| # | Paso | Estado |
|---|---|---|
| 1 | **Formato:** `origen = "propuesta"` y `tema` válidos en cada regla; `[proyecto].propuesta = { giro, roles, cobra, confirmada }` guarda lo que dijo la persona. Cada regla propuesta lleva `reglas.CONFIRM_DOUBT` | hecho (`analyses/reglas.py`, `build_toml`) |
| 2 | **«No» quita la regla** (`reglas.remove_rule`) y la respuesta queda en `business_rule_answers`; «Sí» solo cierra la pregunta, sin nota en la descripción. Esta pregunta se recuerda solo con el **mismo título**: con títulos parecidos («Un cliente…» / «Un profesional… no tiene dos citas») la memoria normal las confundía | hecho (`reglas_respuestas.close`, `apply`) |
| 3 | **Giro sin IA** por los nombres de modelos, tablas, campos y rutas (palabra completa o su plural; con «empieza con» «consultar» contaba como salud) | hecho: acierta `reservas_demo` (📅) e `inventario_demo` (📦). `f1-pitwall` no está en este equipo: falta medirlo |
| 4 | **El agente** (`projects/reglas_propuestas.py`): prompt de §5, solo el paquete del giro elegido, salida en JSON → `build_toml`. Máximo 25 reglas, agrupadas por tema | hecho. **Sin** las pasadas de contradicciones del importador: las reglas son normas generales y cada una se confirma; serían 2 llamadas más a la IA por nada |
| 5 | **Al analizar** (`reglas_auto.pending_document` devuelve `PROPOSAL`): propone con el giro adivinado, sin confirmar | hecho; línea en la terminal «te propuse N reglas» |
| 6 | **Pantalla** (`ProposalCard.tsx`): giro con botones grandes y dibujos, quién lo usa, si cobra; reglas por tema con «Sí, todas aplican» / «Ver una por una»; «¿Me equivoqué de giro? Cambiarlo» | hecho. Falta probarla con una persona (§7) |
| 7 | **Documento real después:** «Tu repositorio ahora trae X: puedes sacar las reglas de ahí» y el botón «Sacar reglas de X» de siempre | hecho (texto en «De dónde vienen las reglas») |
| 8 | **Mensajes:** «Tú confirmaste esta regla: el código tiene que seguirla» en el reporte; «Preparar todo» dice «Primero dime qué reglas propuestas aplican» | hecho |
| 9 | **Camino externo** (`docs/Requisitos_propuestos.md` en el repo) | hecho. `find_documents` lo reconoce (solo ese nombre de Markdown, después de los PDF o Word del equipo de la misma carpeta); «Sacar reglas de Requisitos_propuestos.md» y el análisis (`reglas_auto.pending_document` / `run`) lo leen **sin IA** con `reglas_propuestas.from_markdown` y salen reglas iguales a las de la app: `origen = "propuesta"`, `tema` y la pregunta de confirmación. Se guardan con `RulesStore.save_upload` como cualquier documento; la memoria de respuestas se aplica igual. No hay flujo aparte |
| 10 | Guías | hecho (`GUIA_REGLAS_DE_NEGOCIO.md` §4) |

Endpoints nuevos: `GET`/`POST /api/projects/{id}/reglas/propuesta` (giros y lo que supone el programa / confirmar o
cambiar el giro: si no cambió, no se llama a la IA) y `POST /api/projects/{id}/reglas/confirmar` (`ids` + `si`/`no`).
Pruebas: `backend/tests/test_reglas_propuestas.py` (19, 5 del camino externo), `frontend/tests/unit/steps.test.ts` y
`frontend/tests/unit/rules.test.ts` (`isProposedDoc`, `proposalDetail`).

### Huecos que salieron al construirlo

| # | Hueco | Cómo quedó |
|---|---|---|
| 16 | El mapa le pasaba a la IA **qué rol entra a cada ruta** y si pide sesión. Salieron reglas como «Solo el gerente consulta la auditoría»: copiadas del código, siempre se cumplirían | Ya no se le pasan. Los permisos salen del nombre del rol y del giro («un cajero cobra pero no cambia precios») y cada uno lleva su pregunta de sí o no |
| 17 | La base CRUD no traía el bloqueo por intentos fallidos ni la bitácora con valor anterior y nuevo; el paquete de inventario no decía cómo se calcula el costo | Agregados, con su número de ejemplo y su pregunta |
| 18 | `mapa.build` se cae (`KeyError: 'app'`) si el repo tiene `app.py` **y** una carpeta `app/` | Corregido: los dos módulos se llaman «app» y el índice por nombre guardaba solo el paquete; el router propio ahora se lee del mismo módulo. Prueba: `test_mapa.py::test_app_py_y_carpeta_app_juntos` |
| 19 | Todas las reglas de permisos salen con pregunta: en inventario, 10 de 25 | Aceptable (son de sí o no), pero es la pantalla más larga: medirlo con una persona |

---

## 7. Resultados medidos (GPT-6 Luna, 29/11/2026)

Script: `medir.py` de la sesión (propone para los dos demos sin su documento y lista la referencia al lado). Una sola
corrida por repo.

| Qué medir | Meta | `reservas_demo` | `inventario_demo` |
|---|---|---|---|
| Giro adivinado | correcto | 📅 Citas ✓ | 📦 Inventario ✓ |
| Reglas reales que encontró | ≥ ½ | ~11 de 15 | ~10 de 18 |
| Reglas rotas a propósito que encontró | ≥ ½ | 4 de 4 | 5 de 5 |
| Reglas que salieron del código | 0 | 0 (tras el hueco 16) | 0 (tras el hueco 16) |
| Reglas propuestas | ≤ 25 | 25 | 25 |

Lo que **no** encuentra, y no debe: lo propio de ese negocio (anticipo del 30 %, clientes premium, recordatorio un día
antes, PEPS, unidad base). Eso solo sale si la persona lo escribe con «Escribe una regla con tus palabras».

**Cuidado con estos números:** los paquetes se ajustaron viendo estos dos demos (hueco 17), así que pueden estar
inflados. Antes de darlo por bueno hay que medir con un repo que nadie haya visto, y correr «Preparar todo» completo
sobre las reglas propuestas (aquí solo se midió qué reglas propone, no si sus pruebas las detectan).

**Con una persona:** pendiente. Sentar a alguien que casi no usa computadora frente a Configuración → Reglas, sin
ayuda. Está bien si confirma el giro y las reglas en menos de 5 minutos y sin preguntar qué hacer.

---

## 8. Límites

- Una regla propuesta es lo **normal** en ese giro, no lo que este negocio decidió. Por eso siempre la confirma una
  persona.
- Lo que es propio de un solo negocio (un descuento especial, una excepción) solo aparece si la persona lo escribe con
  «Escribe una regla con tus palabras».
- «Sí, todas aplican» es rápido, pero la persona puede tocarlo sin leer. La concordancia («¿Se le puede creer al
  programa?») y el aviso de reglas que cambiaron entre análisis siguen siendo la red de seguridad.
- Proponer solo necesita modelos o rutas: también se propone en repos sin FastAPI, Flask ni Django (p. ej. módulos de
  Odoo, cuyos modelos `_name`/`_inherit` y `fields.*` ya lee el mapa). Lo que sigue necesitando uno de esos tres es que
  IA voy **escriba las pruebas** (el arnés): en esos repos la tarjeta lo avisa y las reglas se comprueban con las pruebas
  del equipo.
