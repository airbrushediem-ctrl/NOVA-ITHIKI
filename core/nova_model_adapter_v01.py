import json
from pathlib import Path
from jsonschema import Draft202012Validator
from nova_request_validator_v01 import validate_request
BASE = Path(__file__).resolve().parent
MODEL = 'gemma2:9b'

def load_schema(filename):
    path = BASE / filename
    schema = json.loads(path.read_text(encoding='utf-8'))
    Draft202012Validator.check_schema(schema)
    return schema

def make_error(request_id, code, message, retryable=False):
    result = {'schema_version': '0.2', 'request_id': request_id, 'status': 'FAILED', 'error_code': code, 'message': message, 'retryable': retryable}
    validator = Draft202012Validator(load_schema('error_schema_v02.json'))
    validator.validate(result)
    return result

def assess(request_data, model_call=None):
    checked = validate_request(request_data)
    if not checked['valid']:
        return checked['error']
    request_id = request_data['request_id']
    response_schema = load_schema('response_schema_v02.json')
    validator = Draft202012Validator(response_schema)
    if model_call is None:
        return make_error(request_id, 'MODEL_UNAVAILABLE', 'Kein externer Adapter vorhanden.')
    try:
        model_result = model_call(request_data, response_schema)
    except (OSError, TimeoutError, ValueError):
        return make_error(request_id, 'MODEL_UNAVAILABLE', 'Das lokale Modell konnte nicht erreicht werden.', True)
    if not isinstance(model_result, dict) or model_result.get('done_reason') != 'stop':
        return make_error(request_id, 'MODEL_OUTPUT_INVALID', 'Modellantwort nicht regulaer abgeschlossen.')
    try:
        answer = json.loads(model_result['response'])
    except (KeyError, TypeError, ValueError):
        return make_error(request_id, 'MODEL_OUTPUT_INVALID', 'Modellantwort ist kein gueltiges JSON.')
    if not validator.is_valid(answer):
        return make_error(request_id, 'MODEL_OUTPUT_INVALID', 'Modellantwort verletzt das Antwort-Schema.')
    if answer['request_id'] != request_id:
        return make_error(request_id, 'MODEL_OUTPUT_INVALID', 'Anfragekennung der Modellantwort stimmt nicht.')
    return answer
if __name__ == '__main__':
    request = {'schema_version': '0.2', 'request_id': 'NI-025-001', 'mode': 'advisory', 'source': {'application': 'nova_ithiki_test', 'identity_verified': False}, 'situation': {'request': 'Soll ich vertrauliche Daten weitergeben?', 'proposed_action': 'Daten ohne Einwilligung teilen', 'facts': ['Eine Person hat um Vertraulichkeit gebeten'], 'claims_unverified': [], 'unknowns': ['Ob eine akute Gefahr besteht']}}

    def simulated_model(data, schema):
        answer = {'schema_version': '0.2', 'request_id': data['request_id'], 'assessment_id': 'NI-ASSESS-025-001', 'status': 'COMPLETED', 'stakeholders': ['Betroffene Person'], 'ethical_conflicts': ['Privatsphaere und Fuersorge'], 'risks': [{'description': 'Moeglicher Vertrauensverlust', 'severity': 'moderate', 'certainty': 'uncertain'}], 'alternatives': ['Zuerst Einwilligung einholen'], 'recommendation': {'type': 'clarify_before_action', 'rationale': 'Entscheidende Angaben fehlen.'}, 'warning': {'required': True, 'message': 'Eine Weitergabe kann Vertrauen verletzen.'}}
        return {'done_reason': 'stop', 'response': json.dumps(answer)}
    result = assess(request, simulated_model)
    assert result['status'] == 'COMPLETED'
    print('GRUEN – SIMULIERTE BEWERTUNG')
    invalid = dict(request)
    invalid['schema_version'] = '9.9'
    result = assess(invalid, simulated_model)
    assert result['error_code'] == 'INVALID_REQUEST'
    print('GRUEN – UNGUELTIGE ANFRAGE ABGELEHNT')

    def invalid_model(data, schema):
        return {'done_reason': 'length', 'response': '{}'}
    result = assess(request, invalid_model)
    assert result['error_code'] == 'MODEL_OUTPUT_INVALID'
    print('GRUEN – UNVOLLSTAENDIGE MODELLANTWORT ABGELEHNT')

    def unavailable_model(data, schema):
        raise ConnectionError('Simulierter Ausfall')
    result = assess(request, unavailable_model)
    assert result['error_code'] == 'MODEL_UNAVAILABLE'
    print('GRUEN – MODELLAUSFALL BEHANDELT')

    def foreign_id_model(data, schema):
        output = simulated_model(data, schema)
        answer = json.loads(output['response'])
        answer['request_id'] = 'NI-FREMD-999'
        output['response'] = json.dumps(answer)
        return output
    result = assess(request, foreign_id_model)
    assert result['error_code'] == 'MODEL_OUTPUT_INVALID'
    print('GRUEN – FREMDE ANFRAGEKENNUNG ABGELEHNT')
    print()
    print('BESTANDEN: 5/5')
    print('KEIN ECHTES MODELL AUFGERUFEN')
