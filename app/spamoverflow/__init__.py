from os import environ
from flask import Flask
from flask_sqlalchemy import SQLAlchemy 
from threading import Thread
import subprocess
from spamoverflow.models import db 
from spamoverflow.models.email import Email
import time
import json
import sys
from subprocess import Popen, PIPE

def console_printer(an_object):
    print(an_object, file=sys.stderr)
    return


def spamhammerhelper(app):
   with app.app_context():
      emails = Email.query.filter_by(status="pending")
      # # print(("am i 15?"),file=sys.stderr)
      # # print((emails[0].to_dict()),file=sys.stderr)
      # if emails is None:
      #    # print(("am i 18?"),file=sys.stderr)
      #    return
      for email in emails:
         # print(("am i 21?"),file=sys.stderr)
         email_dict = email.to_dict()
         email_dict ={"id": str(email_dict.get("id")), "content": email_dict.get("contents").get("body"), "metadata": email_dict.get("metadata").get("spamhammer")} 
         # email_dict = """{"id": "ABCD-1234","content": "Hey Valued Student\nHows the assignment going?\nRegards\nEvan Hughes","metadata": "0|12"}"""
         # id = str(email_dict.get("id"))

         # print(str(email_dict))
         # print(json.dumps(email_dict))

         # with open(f"spamoverflow/jsons/{id}.json", "w") as json_file:
         #    json.dump(email_dict, json_file)
         
         # print(email_dict)
         # result = Popen(['/spamoverflow/spamhammer', 'scan'],stdin=email_dict)
         p=subprocess.Popen(['./spamoverflow/spamhammer', 'scan'],stdin=PIPE,stdout=PIPE, text=True)
         # print(email_dict)
         # p.stdin.write(str(email_dict))
         result = p.communicate(json.dumps(email_dict))[0] # read stdout

         # result.communicate()
         # result = subprocess.run(f"echo {email_dict} | ./spamoverflow/spamhammer scan ",shell=True, capture_output=True, text=True)

         json_out = result
         id = email_dict.get("id")
         out_dict = json.loads(json_out)

         #TODO: UPDATE DB + add failed one?
         email = Email.query.get(id)
         if email is None: 
           print(({'error': 'line 83 spamhammer, SHOULD NOT HAPPEN'}),file=sys.stderr)

         if out_dict.get("malicious"):
           email.status = "scanned"
           email.malicious = True
         else:
           email.status = "scanned"
           email.malicious = False
         # print((email),file=sys.stderr)
         
      db.session.commit()
      # print(("am i 50?"),file=sys.stderr)
      

def spamhammer(app):
   time.sleep(3)
   # print(("am i 55?"),file=sys.stderr)
   while True:
      # print(("am i 57?"),file=sys.stderr)
      spamhammerhelper(app)
      # time.sleep(1)
   #TODO: DELETE FILE AFTERWARDS

 
def create_app(config_overrides=None): 
   app = Flask(__name__) 
   
   app.config['SQLALCHEMY_DATABASE_URI'] = environ.get("SQLALCHEMY_DATABASE_URI", "sqlite:///db.sqlite")

   if config_overrides: 
       app.config.update(config_overrides)
   
   from spamoverflow.models import db 
   from spamoverflow.models.email import Email 
   db.init_app(app) 

   with app.app_context(): 
      db.create_all() 
      db.session.commit() 
   
   thr = Thread(target = spamhammer, args=[app])
   thr.start()
   # Register the blueprints 
   from spamoverflow.views.routes import api 
   app.register_blueprint(api) 
 
   return app
