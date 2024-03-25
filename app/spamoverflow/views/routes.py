from flask import Blueprint, jsonify, request
from spamoverflow.models import db 
from spamoverflow.models.email import Email
import sys
import re
import time
import datetime
import json
# import asyncio
from uuid import UUID
from multiprocessing import Process
import subprocess
from subprocess import Popen, TimeoutExpired
# from sqlalchemy.types import Unicode

api = Blueprint('api', __name__, url_prefix='/api/v1') 

def console_printer(an_object):
    print(an_object, file=sys.stderr)
    return

@api.route('/health') 
def health():
    """Return a status of 'ok' if the server is running and listening to request"""
    # print("am i making it here")
    return jsonify({"status": "ok"})

@api.route('/customers/<string:id_of_customer>/emails', methods=['GET']) 
def get_emails(id_of_customer):
    limit = request.args.get('limit')
    offset = request.args.get('offset')
    start = request.args.get('start')
    end = request.args.get('end')
    fromvar = request.args.get('from')
    to = request.args.get('to')
    state = request.args.get('state')
    only_malicious = request.args.get('only_malicious')
    #TODO: CREATE FILTER BASED ON ABOVE ARGS
    if not set(request.args.keys()).issubset(set(('limit',"offset","start","end","from","to","state","only_malicious"))):
        return jsonify({'error': 'too many args'}), 400
    
    if not is_valid_uuid(id_of_customer):
        return jsonify({'error': 'inccorrect UUIDv4 format for customer id'}), 400
    # if 
    # # email = Email.query.get()
    #IS THIS THE RIGHT ONE? WITH EMAIL.XYZ or no EMAIL?
    # emails = Email.query.filter(customer_id=id_of_customer).filter(Email.created_at <= end).filter(Email.created_at >= start).filter(status= state)
    email = Email.query.filter_by(customer_id=id_of_customer).first()
    if email is None:
        return jsonify({'error': 'email not found'}), 404 

    query = db.session.query(Email).filter_by(customer_id=id_of_customer)
    # query = Email.query(Email).filter_by(customer_id=id_of_customer)
    # emails = None

    filters = []
    if start:
        filters.append(Email.created_at >= start)
    if end:
        filters.append(Email.created_at <= end)
    if fromvar:
        filters.append(Email.contents['from'].astext == fromvar)
    if to:
        filters.append(Email.contents['to'].astext == to)
    if state:
        filters.append(Email.status == state)
    if only_malicious:
        filters.append(Email.malicious == only_malicious)  # Assuming a boolean field


    if filters:
        query = query.filter(*filters)

    # emails = None
    # if filters:
    #     emails = Email.query(Email).filter_by(customer_id=id_of_customer).filter(*filters)
    # else:
    #     emails = Email.query(Email).filter_by(customer_id=id_of_customer)


    # Apply limit and offset
    if limit:
        query = query.limit(limit)
    if offset:
        query = query.offset(offset)

    # console_printer(request.args)
    # results_l = []
    # results = db.session.execute(query)

    # for result in results:
    #     results_l.append(result.to_dict())
    results = query.all()
    results_list = []
    for result in results:
        results_list.append(result.to_dict())
    #     console_printer(result)    

    # console_printer(results)
    # console_printer(results_list)

    return jsonify(results_list), 200
    pass



@api.route('/customers/<string:id_of_customer>/emails/<int:id>', methods=['GET']) 
def get_email(id_of_customer, id):
    if not is_valid_uuid(id_of_customer):
        return jsonify({'error': 'inccorrect UUIDv4 format for customer id'}), 400
    #db
    email = Email.query.get(id)
    if email is None:
        return jsonify({'error': 'email not found'}), 404 
    
    if not email.customer_id == id_of_customer:
        return jsonify({'error': 'The requested email for the customer does not exist'}), 404 
    
    return jsonify(email.to_dict())

def spamhammer(email):
    time.sleep(1)
    # print(email)
    email = email.to_dict()
    email_dict ={"id": str(email.get("id")), "content": email.get("contents").get("body"), "metadata": email.get("metadata").get("spamhammer")} 
    
    id = str({email.get("id")})

    with open(f"spamoverflow/jsons/{id}.json", "w") as json_file:
        json.dump(email_dict, json_file)
    
    result = subprocess.run(f"./spamoverflow/spamhammer scan --input spamoverflow/jsons/{id}.json",shell=True, capture_output=True, text=True)
    # console_printer(result)

    json_out = result.stdout
    id = int(email.get("id"))
    out_dict = json.loads(json_out)

    #TODO: UPDATE DB + add failed one?
    #
    email = Email.query.get(id)
    if email is None: 
        console_printer(({'error': 'line 83 spamhammer, SHOULD NOT HAPPEN'}))

    if out_dict.get("malicious"):
        email.status = "scanned"
        email.malicious = True
    else:
        email.status = "scanned"
        email.malicious = False
    
    db.session.commit()
    #TODO: DELETE FILE AFTERWARDS
    
        
    return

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
        return jsonify({'error': 'inccorrect UUIDv4 format for customer id'}), 400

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

    db.session.add(email)
    db.session.commit()

    heavy_process = Process(  # Create a daemonic process with heavy "my_func"
        target=spamhammer,
        args = [email]
        # ,daemon=True
    )
    heavy_process.start()

    # spamhammer(email)
    ##all seems to work??? 
    return jsonify(email.to_dict()),201

def is_valid_uuid(uuid_to_test, version=4):
    try:
        uuid_obj = UUID(uuid_to_test, version=version)
    except ValueError:
        return False
    return str(uuid_obj) == uuid_to_test
    pass


@api.route('/customers/<string:id_of_customer>/reports/actors', methods=['GET']) 
def get_actors(id_of_customer):
    # if fromvar:
    #     filters.append(Email.contents['from'].astext == fromvar)
    # if to:
    #     filters.append(Email.contents['to'].astext == to)

    emails = Email.query.filter_by(malicious=True)
    # data_list = []
    actors_dict = {}
    for email in emails:
        actor = email.contents.get("from")
        if actor not in actors_dict:
            actors_dict[actor] = 1
        else:
            actors_dict[actor] += 1
    
    results = [{"id": x[0], "count": x[1]} for x in actors_dict.items()]

    results_dict = {}
    results_dict["data"] = results
    results_dict["total"] = len(results)
    results_dict["generated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

    return jsonify(results_dict), 201


@api.route('/customers/<string:id_of_customer>/reports/domains', methods=['GET']) 
def get_domains(id_of_customer):
    if not is_valid_uuid(id_of_customer):
        return jsonify({'error': 'inccorrect UUIDv4 format for customer id'}), 400
    #db
    #email = Email.query.filter(Email.customer_id == id_of_customer)
    emails = Email.query.filter_by(customer_id=id_of_customer, malicious=True)
    
    if emails is None:
        return jsonify({'error': 'email not found'}), 404
        
    ##WORK ON THIS:
    # domains_dict = {}
    domains_dict = {}
    for email in emails:
        domains = email.get("domains")
        for domain in domains:
            if domain not in domains:
                domains_dict[domain] = 1
            else:
                domains_dict[domain] += 1
        
        console_printer(email.domains)
    
    results = [{"id": x[0], "count": x[1]} for x in domains_dict.items()]
    results_dict = {}
    results_dict["data"] = results
    results_dict["total"] = len(results)
    results_dict["generated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return jsonify(results_dict), 201


@api.route('/customers/<string:id_of_customer>/reports/recipients', methods=['GET'])
def get_recipients(id_of_customer):
    if not is_valid_uuid(id_of_customer):
        return jsonify({'error': 'inccorrect UUIDv4 format for customer id'}), 400
    #db
    emails = Email.query.filter_by(malicious=True)
    
    if emails is None:
        return jsonify({'error': 'email not found'}), 404
        
    ##WORK ON THIS:
    # recipients_dict = {}
    recipients_dict = {}
    for email in emails:
        recipient = email.contents.get("to")
        if recipient not in recipients_dict:
            recipients_dict[recipient] = 1
        else:
            recipients_dict[recipient] += 1
    
    results = [{"id": x[0], "count": x[1]} for x in recipients_dict.items()]

    results_dict = {}
    results_dict["data"] = results
    results_dict["total"] = len(results)
    results_dict["generated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return jsonify(results_dict), 201

    # return jsonify([e for e in email.to_dict().get("domains")])
