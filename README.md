# Strands SDK + Amazon Bedrock Travel Agent (`s2026q4c-strands1-DavidTorres`)

Implementación del laboratorio **Create Advanced AI Agents with Strands SDK and Amazon Bedrock** (`SPL-DY-300-MLSTRS-1`).

## Capacidades Implementadas
1. **Agente base con Strands SDK (`src/lambda_function.py` & `template.yaml`):** Orquestación agéntica en código con herramienta personalizada `@tool flight_search` y plantilla serverless AWS SAM.
2. **Integración de API externas (`http_request`):** Consulta en tiempo real a la API del Servicio Meteorológico Nacional (`api.weather.gov`).
3. **Administración de sesiones (Memoria multi-turno):** Persistencia del historial de conversación por `session_id` (DynamoDB en producción / almacenamiento local en `test_local.py`).
4. **RAG sobre datos privados (`retrieve`):** Búsqueda sobre el catálogo privado de operadores turísticos (`seattletouroperators.txt`) diseñado para Amazon Bedrock Knowledge Bases.

## Ejecución Local
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r strands-travel-agent/src/requirements.txt "strands-agents[ollama]"
cd strands-travel-agent
python test_local.py
