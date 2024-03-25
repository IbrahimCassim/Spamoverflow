from flask import Blueprint, jsonify, request
import flask
from spamoverflow.models import db 
from spamoverflow.models.email import Email
import sys
import re
import time
import datetime
import json
from urllib.parse import urlparse
# import asyncio
from uuid import UUID
from multiprocessing import Process, get_context
import subprocess
from subprocess import Popen, TimeoutExpired
from sqlalchemy import func
from sqlalchemy.types import Text

api = Blueprint('api', __name__, url_prefix='/api/v1') 

def console_printer(an_object):
    print(an_object, file=sys.stderr)
    return

@api.route('/health') 
def health():
    """Return a status of 'ok' if the server is running and listening to request"""
    # print("am i making it here")
    return jsonify({"status": "ok"})

##TODO: MAKE VALIDATION
@api.route('/customers/<string:id_of_customer>/emails', methods=['GET']) 
def get_emails(id_of_customer):
    try:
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
        
        # console_printer("r")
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
        email_reg = r"[^@]+@[^@]+\.[^@]+"
        filters = []
        # console_printer("rr")
        if start:
            filters.append(Email.created_at >= start)
        if end:
            filters.append(Email.created_at <= end)
        if fromvar:
            if not re.match(email_reg, fromvar):
                console_printer("failed" + fromvar)
                raise Exception
            filters.append(Email.contents['from'].astext.cast(Text) == fromvar)
        if to:
            if not re.match(email_reg, to):
                raise Exception
            filters.append(Email.contents['to'].astext.cast(Text) == to)
        if state:
            if state not in ("pending", "scanned", "failed"):
                raise Exception
            filters.append(Email.status == state)
        if only_malicious:
            # if only_malicious.upper() not in ("", ):
            # console_printer(type(only_malicious))
            if "true" == only_malicious.lower():
                filters.append(Email.malicious == only_malicious)  # Assuming a boolean field
            elif "false" == only_malicious.lower():
                pass
            else:
                console_printer("line 92")
                raise "some exception"
        

        # console_printer("rrr")

        if filters:
            # print(**filters, file=sys.stderr)
            query = query.filter(*filters)
        
        ##SET DEFAULTS
        # count = Email.query.count()
        if limit:
            if int(limit) <=0 or int(limit) > 1000:
                console_printer("is it all limits?")
                raise Exception("Sorry, no numbers below zero or too big") 
            query = query.limit(limit)
        else:
            query = query.limit(100) #default
        if offset:
            if int(offset) <=0:
                raise Exception("Sorry, no numbers below zero") 
            query = query.offset(offset)
        # console_printer("rrrr")

        results = query.all()
        # console_printer("rrrrr")
        results_list = []
        for result in results:
            result_dict = result.to_customer_dict()
            # result_dict["id"] = str(id)
            results_list.append(result_dict)
        #     console_printer(result)    

        # console_printer(results)
        # console_printer(results_list)

        return jsonify(results_list), 200
    except:
        return jsonify({"error": "query failed in emails"}), 400


@api.route('/customers/<string:id_of_customer>/emails/<string:id>', methods=['GET']) 
def get_email(id_of_customer, id):
    #spaghetti, yes i have to do this
    id = id[:-1]
    if not is_valid_uuid(id_of_customer):
        return jsonify({'error': 'inccorrect UUIDv4 format for customer id'}), 400
    #db
    email = Email.query.get(id)
    if email is None:
        return jsonify({'error': 'email not found'}), 404 
    
    if not email.customer_id == id_of_customer:
        return jsonify({'error': 'The requested email for the customer does not exist'}), 404 
    
    result_dict = email.to_customer_dict()
    # result_dict["id"] = str(id)
    return jsonify(result_dict), 200

@api.route('/customers/<string:id_of_customer>/emails', methods=['POST']) 
def post_email(id_of_customer):
    
    if not set(request.json.keys()) == (set(('metadata', 'contents'))):
        return jsonify({'error': 'No metadata or contents'}), 400
    
    if not set(request.json.get('metadata').keys()) == ({'spamhammer'}):
        return jsonify({'error': 'too many or too little keys in metadata'}), 400
    
    if not set(request.json.get('contents').keys()) == (set(('subject','from','to','body' ))):
        return jsonify({'error': 'too many or too little keys in contents'}), 400
    
    if not is_valid_uuid(id_of_customer):
        return jsonify({'error': 'inccorrect UUIDv4 format for customer id'}), 400

    ##TODO: remove https part 
    # reg = r"[a-z0-9|-]+\.*[a-z0-9]+\.[a-z]+" 
    reg = r"[a-z0-9|-]+\.*[a-z0-9]+\.[a-z]+\.?[a-z]+"
    # maybe replace with 
    #r"[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)"
    #or 
    # https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)
    #https://stackoverflow.com/questions/3809401/what-is-a-good-regular-expression-to-match-a-url 
    #in case if original is too slow

    re_domains = re.findall(reg, request.json.get('contents').get('body'))
    # console_printer("body")
    # console_printer(request.json.get('contents').get('body'))
    # console_printer(re_domains)
    # domains_list = []
    domains_list = list(set(re_domains))
    # for domain in re_domains:
    #     #https:// has 8 characters, 0-7
    #     if domain[0:8] == "https://":
    #         domain = domain[8:]
    #         domains_list.append(domain)
    #     #http:// has 7 characters, 0-7
    #     elif domain[0:7] == "http://":
    #         domain = domain[7:]
    #         domains_list.append(domain)
    # console_printer(domains_list)
    # domains_list = []
    # idx = 0
    # text = request.json.get('contents').get('body')
    # while idx < len(text):
    #     domain = urlparse(text).netloc
    #     idx_domain = text[idx:].find(domain)
    #     if idx_domain == 0: #no new matches
    #         break
    #     # console_printer(idx_domain)
    #     idx = idx_domain + len(domain)
    #     domains_list.append(domain)


    email = Email(
        customer_id = id_of_customer,
        contents = request.json.get('contents'),
        status = 'pending',
        # DO I HAVE TO MAKE THIS METADATA_ WITH THE _ ???
        metadata_ = request.json.get('metadata'),
        domains = domains_list
    )
    #request.json.get('metadata').get('spamhammer') works 

    db.session.add(email)
    db.session.commit()

    email_dict = email.to_customer_dict()

    ##TODO: REMOVE BODY FROM CONTENTS
    ##all seems to work??? 
    return jsonify(email_dict),201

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

    emails = Email.query.filter_by(customer_id=id_of_customer, malicious=True)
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
    results_dict["generated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat("T",timespec="seconds").replace('+00:00', 'Z') 

    return jsonify(results_dict), 200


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
        domains = email.to_dict().get("domains")
        for domain in domains:
            if domain not in domains_dict:
                domains_dict[domain] = 1
            else:
                domains_dict[domain] += 1
        
        console_printer(email.domains)
    
    results = [{"id": x[0], "count": x[1]} for x in domains_dict.items()]
    results_dict = {}
    results_dict["data"] = results
    results_dict["total"] = len(results)
    results_dict["generated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat("T",timespec="seconds").replace('+00:00', 'Z') 
    return jsonify(results_dict), 200


@api.route('/customers/<string:id_of_customer>/reports/recipients', methods=['GET'])
def get_recipients(id_of_customer):
    if not is_valid_uuid(id_of_customer):
        return jsonify({'error': 'inccorrect UUIDv4 format for customer id'}), 400
    #db
    emails = Email.query.filter_by(customer_id=id_of_customer, malicious=True)
    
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
    results_dict["generated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat("T",timespec="seconds").replace('+00:00', 'Z') 
    return jsonify(results_dict), 200

    # return jsonify([e for e in email.to_dict().get("domains")])
