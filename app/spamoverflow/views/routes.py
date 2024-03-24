from flask import Blueprint, jsonify, request
import sys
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

@api.route('/customers/<int:customer_id>/emails', methods=['POST']) 
def post_email(customer_id):
    print(set(request.json.keys()), file=sys.stderr)
    console_printer(request.json.contents)
    return jsonify({"df": "dfd"})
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
