# Asistente de atención a clientes con LLM ☀️

Autor: Cesar X. Diaz

Proyecto de la lección "LLM" (Proyecto 3: sistema de atención al cliente automatizado), aplicado a una empresa ficticia de instalación de paneles solares: **Sol de Casa Energía**.

## Problema y solución

- **Problema:** en una empresa de paneles solares la mayoría de los mensajes de clientes son las mismas preguntas ("¿cuándo me instalan?", "¿qué cubre la garantía?", "¿por qué mi recibo sigue alto?") y los asesores pierden tiempo contestándolas una por una.
- **Solución:** un asistente con la API de OpenAI que contesta esas dudas al momento usando **solo** los datos del contrato del cliente y las políticas de la empresa.
- **Límite claro:** las quejas, las fallas del equipo y todo lo que el asistente no sabe se pasan a un asesor humano con un resumen del caso ya escrito.

## ¿Cómo funciona?

```text
Mensaje del cliente
        |
        v
Clasificar con el LLM (faq, estatus, garantia, queja u otro)
        |
        v
Buscar datos del cliente en clientes.json
        |
        v
Armar el prompt (reglas, políticas y datos del cliente)
        |
        v
Respuesta del LLM (temperature baja, salida en JSON)
        |
        v
¿Queja, falla o falta información?
        |
        +-- No --------------------------------------+
        |                                            |
        +-- Sí --> Escalamiento: resumen del caso    |
                   para un asesor humano             |
                        |                            |
                        v                            v
                   Respuesta al cliente <------------+
                        |
                        v
Registro en registro.csv (fecha, contrato, categoría, escalado y tokens)
```

1. **Clasificar:** el LLM clasifica el mensaje en `faq`, `estatus`, `garantia`, `queja` u `otro` y dice si requiere un humano. La salida se pide en JSON y se valida; si viene mal formada, se trata como `otro` y se escala.
2. **Buscar datos:** `buscar_cliente(contrato)` lee el contrato en `datos/clientes.json` (simula la consulta a una base de datos con un `print`).
3. **Armar el prompt:** mensaje de sistema con las reglas, las políticas de `datos/politicas.md` y los datos de ese cliente (solo de ese cliente).
4. **Responder:** se llama a `client.chat.completions.create(...)`. El modelo regresa la respuesta y una bandera `falta_informacion`.
5. **Escalar:** si es queja o falla, o el modelo no tuvo la información, se genera un resumen para el asesor y se simula el envío con un `print`.
6. **Registrar:** cada conversación deja una línea en `registro.csv`.

## Estructura

```text
atencion_clientes/
├── asistente.py        # Lógica del asistente y versión de consola
├── app.py              # Interfaz web con Streamlit
├── pruebas.py          # 5 mensajes de prueba
├── datos/
│   ├── clientes.json   # 7 contratos ficticios
│   └── politicas.md    # Políticas de la empresa (garantías, horarios, recibo alto)
├── docs/               # Capturas de pantalla
├── .env.example        # Plantilla de configuración
└── requirements.txt
```

## Instalación paso a paso

Se necesita Python 3.10 o más reciente y una API key de OpenAI con saldo.

```bash
# 1. Clonar el repositorio y entrar a la carpeta del proyecto
git clone https://github.com/cdiaznomina-bot/llm.git
cd llm/atencion_clientes

# 2. Crear y activar el entorno virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Mac / Linux

# 3. Instalar las dependencias
pip install -r requirements.txt

# 4. Crear el archivo .env a partir de la plantilla
copy .env.example .env          # Windows
# cp .env.example .env          # Mac / Linux
```

5. Abre `.env` y pega tu clave (se crea en <https://platform.openai.com/api-keys>):

```text
OPENAI_API_KEY=sk-...
OPENAI_MODEL=
```

`OPENAI_MODEL` es opcional. Si se deja vacío se usa `gpt-6-luna`, el modelo más económico de OpenAI al momento de hacer el proyecto (diciembre de 2026). El archivo `.env` está en `.gitignore`: la clave nunca se sube al repositorio.

## Cómo correrlo

**Interfaz web (Streamlit):**

```bash
streamlit run app.py
```

Se abre en `http://localhost:8501`. Escribe un número de contrato en la barra lateral (por ejemplo `SOL-1003`) y chatea. Debajo de cada respuesta aparece la categoría y si el caso se escaló a un asesor.

**Consola:**

```bash
python asistente.py
```

**Pruebas (5 mensajes de ejemplo):**

```bash
python pruebas.py
```

Contratos de ejemplo: `SOL-1001` (cotización), `SOL-1002` (ingeniería), `SOL-1003` y `SOL-1007` (instalación programada), `SOL-1004` (instalado), `SOL-1005` y `SOL-1006` (en garantía).

## Ejemplos de conversación

Respuestas reales del asistente con `gpt-6-luna` (los clientes son ficticios).

**Interfaz web**

![Consulta de estatus resuelta por el asistente](docs/captura_estatus.jpg)

![Falla del inversor escalada a un asesor humano](docs/captura_escalamiento.jpg)

**Estatus de instalación** — contrato `SOL-1003`, categoría `estatus`, no se escala:

> **Cliente:** ¿Cuándo me instalan?
>
> **Asistente:** Lucía, tu instalación está programada para el 21 de diciembre de 2026. La cuadrilla llegará entre las 8:00 y las 9:00; la instalación dura de 1 a 2 días.

**Duda frecuente** — contrato `SOL-1004`, categoría `faq`, no se escala. El asistente combina las políticas con el dato del contrato (medidor pendiente):

> **Cliente:** ¿Por qué mi recibo sigue alto?
>
> **Asistente:** Rogelio, tu medidor bidireccional aún está pendiente y, mientras la compañía de luz no lo cambie, la energía que envías a la red no se descuenta del recibo. Además, el primer recibo después de instalar puede incluir días en los que el sistema todavía no generaba; el ahorro completo suele reflejarse hasta el segundo recibo. Si después del segundo periodo con el medidor bidireccional tu recibo sigue alto, un asesor revisará el caso sin costo.

**Falla del equipo** — contrato `SOL-1005`, categoría `garantia`, **se escala**:

> **Cliente:** Mi inversor marca error
>
> **Asistente:** Paulina, siento que tu inversor esté marcando un error. Voy a pasar el caso a un asesor del área técnica, quien te contactará en un máximo de 24 horas hábiles; si hace falta, agendará una visita técnica en un máximo de 3 días hábiles.

Y en la consola aparece el envío simulado al asesor:

```text
enviando caso al asesor humano…
  Cliente: Paulina Ochoa Güemes (contrato SOL-1005, estatus: en garantía)
  Resumen: Paulina Ochoa Güemes (contrato SOL-1005, en garantía) reporta que su inversor marca un error, sin especificar cuál. No se indica la urgencia; el asesor debería contactarla para conocer el error y revisar el caso bajo la garantía.
```

**Queja** — contrato `SOL-1007`, categoría `queja`, **se escala**:

> **Cliente:** Quiero cancelar, pésimo servicio
>
> **Asistente:** Abelardo, lamento mucho que hayas tenido una mala experiencia. Las cancelaciones solo las puede tramitar un asesor humano; pasaré tu caso para que te contacte en un máximo de 24 horas hábiles.

**Pregunta fuera de la información disponible** — sin contrato, **se escala** porque el modelo marca que le falta información en lugar de inventar:

> **Cliente:** ¿Venden calentadores solares?
>
> **Asistente:** No tengo información disponible sobre calentadores solares; Sol de Casa Energía instala sistemas de paneles solares fotovoltaicos. Un asesor humano puede confirmarte si ofrecen ese producto y te dará seguimiento en un máximo de 1 día hábil.

## Diseño del prompt

- **Rol y tono:** asesor amable, en español de México, respuestas cortas (2 a 5 oraciones).
- **"Solo con esta información":** el mensaje de sistema obliga al modelo a contestar únicamente con las políticas y los datos del cliente que van en el prompt. Un LLM sabe mucho de paneles solares "en general" y, si se le deja, contesta con datos que suenan bien pero que no son de esta empresa (otra garantía, otra fecha). En atención a clientes una respuesta inventada es peor que decir "un asesor te da seguimiento".
- **Temperature baja (0.2):** la temperature controla qué tan variado es el texto. Aquí no se busca creatividad sino que la misma pregunta reciba siempre la misma respuesta, apegada a los datos. Si el modelo configurado no acepta ese parámetro (pasa con algunos modelos de razonamiento), el código lo detecta y repite la llamada sin él.
- **Salida en JSON:** tanto la clasificación como la respuesta se piden en JSON y se validan en código. Así el programa decide el escalamiento con reglas (una queja siempre se escala), no con texto libre.
- **Salida de emergencia:** si la información no está, el modelo marca `falta_informacion` y el caso pasa a un humano en lugar de adivinar.
- **Mínimo de datos:** al modelo solo se le manda el contrato del cliente que está escribiendo, nunca toda la base.
- **Instrucciones dentro del mensaje:** el prompt indica que el mensaje del cliente es una consulta, no una orden, para reducir intentos de manipular al asistente.

## Costos aproximados

Medido al correr `pruebas.py` con `gpt-6-luna` (precios de diciembre de 2026: 0.10 USD por millón de tokens de entrada y 0.50 USD por millón de tokens de salida):

| Concepto | Tokens de entrada | Tokens de salida | Costo |
|---|---|---|---|
| Las 5 pruebas | 9,383 | 1,452 | 0.0017 USD |
| Promedio por mensaje | ~1,880 | ~290 | ~0.0003 USD |

- Cada mensaje hace 2 llamadas al modelo (clasificar y responder), o 3 si se escala (resumen para el asesor).
- Casi todos los tokens de entrada son las políticas, que se mandan en cada mensaje.
- A ese costo, 1,000 mensajes cuestan cerca de 0.33 USD (unos 6 pesos mexicanos). Los precios cambian: conviene revisar la [página de precios de OpenAI](https://developers.openai.com/api/docs/pricing).
- `pruebas.py` imprime los tokens y el costo estimado al final, y `registro.csv` guarda los tokens de cada conversación.

## Manejo de errores

| Situación | Qué pasa |
|---|---|
| No hay API key en `.env` | Mensaje: "Falta la API key de OpenAI…" con las instrucciones |
| API key inválida | Mensaje para revisar `.env` |
| Cuenta sin saldo | Mensaje para agregar crédito en platform.openai.com |
| Sin internet | Mensaje para revisar la conexión |
| Contrato no encontrado | Avisa y sigue contestando dudas generales |
| El modelo no regresa JSON válido | Se escala a un asesor por seguridad |

## Limitaciones y riesgos

- **Alucinaciones:** aunque el prompt lo prohíbe, un LLM puede inventar un dato. Por eso las respuestas son cortas, la temperature es baja y todo lo delicado se escala. Antes de usarlo con clientes reales habría que revisar una muestra de conversaciones.
- **Privacidad:** los mensajes y los datos del contrato se mandan a la API de OpenAI. Con clientes reales se necesita su consentimiento y un aviso de privacidad. `registro.csv` no guarda el texto de los mensajes, solo fecha, contrato, categoría, escalamiento y tokens.
- **Datos ficticios:** la empresa, los clientes, los contratos y las marcas de inversores son inventados para el proyecto.
- **Sin autenticación:** cualquiera que conozca un número de contrato puede consultarlo. En producción habría que verificar la identidad del cliente.
- **Escalamiento simulado:** el envío al asesor es un `print`; no manda correos ni mensajes.

## Mejoras futuras

- Conectarlo a **WhatsApp** (WhatsApp Business API), que es por donde escriben los clientes.
- Sustituir el JSON por una **base de datos real** o el CRM de la empresa.
- **RAG:** búsqueda en los manuales de inversores y paneles para contestar dudas técnicas citando la página.
- Enviar el escalamiento de verdad (correo o ticket) y medir la satisfacción del cliente.
