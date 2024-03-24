from flask import Blueprint, jsonify, request
from spamoverflow.models import db 
from spamoverflow.models.email import Email
import sys
import re
api = Blueprint('api', __name__, url_prefix='/api/v1') 

def console_printer(an_object):
    print(an_object, file=sys.stderr)
    return
 
@api.route('/health') 
def health():
    """Return a status of 'ok' if the server is running and listening to request"""
    print("am i making it here")
    return jsonify({"status": "ok"})

@api.route('/customers/<int:customer_id>/emails', methods=['GET']) 
def get_emails(customer_id):
    pass

# @api.route('/customers/<int:customer_id>/emails/<int:id>', methods=['GET']) 
# def get_email(customer_id, id):
#     pass

@api.route('/customers/<int:id_of_customer>/emails', methods=['POST']) 
def post_email(id_of_customer):
    print(set(request.json.keys()), file=sys.stderr)
    console_printer(request.json.get('contents'))
    # if not set(request.json.keys()).issubset(set(('metadata', 'contents'))):
    #     return jsonify({'error': 'extra fields'}), 400
    
    # if "metadata" not in request.json or "contents" not in request.json:
    #     return jsonify({'error': 'missing metadata or contents'}), 400
    
    if not set(request.json.keys()) == (set(('metadata', 'contents'))):
        return jsonify({'error': 'No metadata or contents'}), 400
    
    # console_printer(set(request.json.get('metadata').keys()))
    # console_printer(('spamhammer'))
    if not set(request.json.get('metadata').keys()) == ({'spamhammer'}):
        return jsonify({'error': 'too many or too little keys in metadata'}), 400
    
    if not set(request.json.get('contents').keys()) == (set(('subject','from','to','body' ))):
        return jsonify({'error': 'too many or too little keys in contents'}), 400
    reg = r"(https?:\/\/(?:www\.|(?!www))[a-zA-Z0-9][a-zA-Z0-9-]+[a-zA-Z0-9]\.[^\s]{2,}|www\.[a-zA-Z0-9][a-zA-Z0-9-]+[a-zA-Z0-9]\.[^\s]{2,}|https?:\/\/(?:www\.|(?!www))[a-zA-Z0-9]+\.[^\s]{2,}|www\.[a-zA-Z0-9]+\.[^\s]{2,})" 
    # maybe replace with 
    #[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*) 
    #or 
    # https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)
    #https://stackoverflow.com/questions/3809401/what-is-a-good-regular-expression-to-match-a-url 
    #in case if original is too slow

    re_domains = re.findall(reg, request.json.get('contents').get('body'))
    
    email = Email(
        customer_id = id_of_customer,
        contents = request.json.get('contents'),
        status = 'pending',
        metadata = request.json.get('metadata'),
        domains = re_domains
    )

    db.session.add(email)
    db.session.commit()

    return jsonify(email.to_dict()),201
    pass

# @api.route('/customers/<int:customer_id>/reports/actors', methods=['GET']) 
# def get_actors(customer_id):
#     pass

# @api.route('/customers/<int:customer_id>/reports/domains', methods=['GET']) 
# def get_domains(customer_id):
#     pass

# @api.route('/customers/<int:customer_id>/reports/recipients', methods=['GET'])
# def get_recipients(customer_id):
#     pass
