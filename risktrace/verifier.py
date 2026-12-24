"""Deterministic evidence references and fail-closed draft checks.

A valid citation does not establish semantic support for a claim.
"""

def verify_report(report, returned_evidence, case_id):
    errors=[]
    if not isinstance(report, dict): return ['Report must be an object']
    if report.get('transaction_id') != case_id: errors.append('Case mismatch')
    if report.get('recommendation') not in ('MANUAL_REVIEW','INSUFFICIENT_EVIDENCE'):
        errors.append('Invalid recommendation')
    observations=report.get('observations')
    if not isinstance(observations,list): return errors + ['Observations must be a list']
    for item in observations:
        if not isinstance(item,dict) or not isinstance(item.get('statement'),str) or not item['statement'].strip():
            errors.append('Invalid observation'); continue
        refs=item.get('evidence_ids')
        if not isinstance(refs,list) or not refs or any(not isinstance(ref,str) or ref not in returned_evidence for ref in refs):
            errors.append('Missing or unknown evidence reference')
    if not observations and report.get('recommendation') != 'INSUFFICIENT_EVIDENCE':
        errors.append('Empty report must abstain')
    return errors

