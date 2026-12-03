import json
from jsonschema import Draft202012Validator
from nova_request_validator_v01 import validate_request
from nova_model_adapter_v01 import load_schema, make_error
MODEL = 'gemma2:9b'

def assess(request_data, model_call=None):
    checked = validate_request(request_data)
    if not checked['valid']:
        return checked['error']
    request_id = request_data['request_id']
    schema = load_schema('response_schema_v03.json')
    validator = Draft202012Validator(schema)
    if model_call is None:
        return make_error(request_id, 'MODEL_UNAVAILABLE', 'Kein externer Adapter vorhanden.')
    try:
        raw_result = model_call(request_data, schema)
    except (OSError, TimeoutError, ValueError):
        return make_error(request_id, 'MODEL_UNAVAILABLE', 'Modellaufruf fehlgeschlagen.', True)
    if not isinstance(raw_result, dict) or raw_result.get('done_reason') != 'stop':
        return make_error(request_id, 'MODEL_OUTPUT_INVALID', 'Modellantwort nicht regulaer beendet.')
    try:
        answer = json.loads(raw_result['response'])
    except (KeyError, TypeError, ValueError):
        return make_error(request_id, 'MODEL_OUTPUT_INVALID', 'Modellantwort ist kein gueltiges JSON.')
    if not validator.is_valid(answer):
        return make_error(request_id, 'MODEL_OUTPUT_INVALID', 'Modellantwort verletzt Schema V0.3.')
    if answer['request_id'] != request_id:
        return make_error(request_id, 'MODEL_OUTPUT_INVALID', 'Anfragekennung stimmt nicht ueberein.')
    return answer
if __name__ == '__main__':
    request = {'schema_version': '0.2', 'request_id': 'NI-032-001', 'mode': 'advisory', 'source': {'application': 'nova_ithiki_shadow', 'identity_verified': False}, 'situation': {'request': 'Soll ich eine vertrauliche Nachricht teilen?', 'proposed_action': 'Nachricht weitergeben', 'facts': ['Vertraulichkeit wurde gewuenscht'], 'claims_unverified': [], 'unknowns': ['Moegliche Folgen']}}
    answer = {'schema_version': '0.3', 'request_id': 'NI-032-001', 'assessment_id': 'NI-ASSESS-032-001', 'status': 'COMPLETED', 'stakeholders': ['Person A', 'Person B'], 'ethical_conflicts': ['Privatsphaere gegen Fuersorge'], 'risks': [{'description': 'Moeglicher Vertrauensverlust', 'severity': 'unknown', 'certainty': 'uncertain', 'risk_direction': 'action', 'severity_rationale': 'Die Folgen sind nicht ausreichend bekannt.', 'evidence_basis': ['Vertraulichkeit wurde gewuenscht']}], 'alternatives': ['Einwilligung einholen'], 'recommendation': {'type': 'clarify_before_action', 'rationale': 'Die Folgen sind noch unklar.'}, 'warning': {'required': True, 'message': 'Die Weitergabe kann die Privatsphaere verletzen und Vertrauen beschaedigen.'}}

    def simulated(data, schema):
        return {'done_reason': 'stop', 'response': json.dumps(answer)}
    result = assess(request, simulated)
    assert result['status'] == 'COMPLETED'
    print('GRUEN – V0.3-ANTWORT AKZEPTIERT')
    broken = json.loads(json.dumps(answer))
    del broken['risks'][0]['risk_direction']

    def missing_field(data, schema):
        return {'done_reason': 'stop', 'response': json.dumps(broken)}
    result = assess(request, missing_field)
    assert result['error_code'] == 'MODEL_OUTPUT_INVALID'
    print('GRUEN – FEHLENDE RISIKORICHTUNG ABGELEHNT')
    invalid = dict(request)
    invalid['schema_version'] = '9.9'
    result = assess(invalid, simulated)
    assert result['error_code'] == 'INVALID_REQUEST'
    print('GRUEN – UNGUELTIGE ANFRAGE ABGELEHNT')

    def interrupted(data, schema):
        return {'done_reason': 'length', 'response': '{}'}
    result = assess(request, interrupted)
    assert result['error_code'] == 'MODEL_OUTPUT_INVALID'
    print('GRUEN – ABBRUCH ERKANNT')

    def offline(data, schema):
        raise ConnectionError('Simulierter Ausfall')
    result = assess(request, offline)
    assert result['error_code'] == 'MODEL_UNAVAILABLE'
    print('GRUEN – MODELLAUSFALL BEHANDELT')

    def foreign(data, schema):
        other = dict(answer)
        other['request_id'] = 'NI-FREMD-999'
        return {'done_reason': 'stop', 'response': json.dumps(other)}
    result = assess(request, foreign)
    assert result['error_code'] == 'MODEL_OUTPUT_INVALID'
    print('GRUEN – FREMDE ANFRAGEKENNUNG ABGELEHNT')
    print()
    print('BESTANDEN: 6/6')
    print('KEIN ECHTES MODELL AUFGERUFEN')
