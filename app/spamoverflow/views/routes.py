from flask import Blueprint, jsonify, request
from spamoverflow.models import db 
from spamoverflow.models.email import Email
import sys
import re
import time
import json
# import asyncio
from uuid import UUID
from multiprocessing import Process
import subprocess
from subprocess import Popen, TimeoutExpired
api = Blueprint('api', __name__, url_prefix='/api/v1') 

def console_printer(an_object):
    print(an_object, file=sys.stderr)
    return

@api.route('/health') 
def health():
    """Return a status of 'ok' if the server is running and listening to request"""
    print("am i making it here")
    return jsonify({"status": "ok"})

@api.route('/customers/<string:id_of_customer>/emails', methods=['GET']) 
def get_emails(id_of_customer):
    console_printer('before or after1?')
    # asyncio.create_task(spamhammer('meh'))
    # asyncio.to_thread( awaotasyncio.to_thread(spamhammer('meh')))
    email = '{"id": "ABCD-1234","content": "Hey Valued Student\nHows the assignment going?\nRegards\nEvan Hughes","metadata": "0|12"}'

    # email = email.replace('"','\"')
    heavy_process = Process(  # Create a daemonic process with heavy "my_func"
        target=spamhammer,
        args = [email]
        ,daemon=True
    )
    heavy_process.start()
    # proc = Popen(['ls'])
    # outs = ""
    # errs = ""
    # try:
    #     outs, errs = proc.communicate(timeout=15)
    #     console_printer((outs, errs))
    # except TimeoutExpired:
    #     proc.kill()
    #     outs, errs = proc.communicate()
    #     console_printer((outs, errs))

    console_printer('before or after2?')
    return jsonify({"wait": "up"}), 200
    pass

def spamhammer(email):
    time.sleep(1)
    # print(email)
    email = email.to_dict()
    email_dict ={"id": email.get("id"), "content": email.get("contents").get("body"), "metadata": email.get("metadata").get("spamhammer")} 
    with open("spamoverflow/jsons/first.json", "w") as json_file:
        json.dump(email_dict, json_file)
    # result = subprocess.run(["echo", "-n", email, "|", "./spamoverflow/spamhammer", "scan"], capture_output=True, text=True)
    # result = subprocess.run(["echo", email, "|", "./spamoverflow/spamhammer", "scan","|", "tr", "-d", "\n"],shell=True, capture_output=True)
    
    # result = subprocess.run(["echo", "-n", email, "|", "./spamoverflow/spamhammer", "scan"], capture_output=True, text=True)
    result = subprocess.run("./spamoverflow/spamhammer scan --input spamoverflow/jsons/first.json",shell=True, capture_output=True, text=True)
    console_printer(result)

    # result = subprocess.run(["bash", "-c", "./spamoverflow/spamhammer scan --input spamoverflow/jsons/first.json","|", "tr", "-d", "\n"], shell=True, capture_output=True, text=True)
    # console_printer("fin")
    # console_printer(result)
    # console_printer(result.stdout)
    # result = subprocess.run(["bash", "-c", "'./spamoverflow/spamhammer'"], shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    # console_printer("fin")
    # console_printer(result)
    # console_printer(result.stdout)
    # result = subprocess.run(["bash", "-c", "./spamoverflow/spamhammer scan --input spamoverflow/jsons/first.json"], shell=True,  text=True, stderr=subprocess.STDOUT)
    # console_printer("fin")
    # console_printer(result)
    # console_printer(result.stdout)
   

    pass

# @api.route('/customers/<int:customer_id>/emails/<int:id>', methods=['GET']) 
# def get_email(customer_id, id):
#     pass

@api.route('/customers/<string:id_of_customer>/emails', methods=['POST']) 
def post_email(id_of_customer):
    # print(set(request.json.keys()), file=sys.stderr)
    # console_printer(request.json.get('contents'))
    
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
    
    # uuid_validated = False
    # try:
    #     uuid_validated = is_valid_uuid(id_of_customer)
    # except ValueError:
    #     return jsonify({'error': 'inccorrect UUIDv4 format for customer id'})
    if not is_valid_uuid(id_of_customer):
        return jsonify({'error': 'inccorrect UUIDv4 format for customer id'})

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
        # DO I HAVE TO MAKE THIS METADATA_ WITH THE _ ???
        metadata_ = request.json.get('metadata'),
        domains = re_domains
    )
    #request.json.get('metadata').get('spamhammer') works 

    ######################################
    ##TODO: ADD SPAM HAMMER ASYNCHRONOUS##
    ######################################

    # db.session.add(email)
    # db.session.commit()

    # heavy_process = Process(  # Create a daemonic process with heavy "my_func"
    #     target=spamhammer,
    #     args = [email]
    #     # ,daemon=True
    # )
    # heavy_process.start()

    spamhammer(email)
    ##all seems to work??? 
    return jsonify(email.to_dict()),201
    pass

def is_valid_uuid(uuid_to_test, version=4):
    try:
        uuid_obj = UUID(uuid_to_test, version=version)
    except ValueError:
        return False
    return str(uuid_obj) == uuid_to_test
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
