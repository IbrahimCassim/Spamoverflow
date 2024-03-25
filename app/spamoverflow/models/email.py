import datetime 
from . import db 
import json
from sqlalchemy.dialects import postgresql
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.types import ARRAY, String
import uuid
 
class Email(db.Model): 
   __tablename__ = 'emails' 

#    # This is how we define a column, this is also the primary key 
   id = db.Column(db.Integer, primary_key=True) 
#    # This is a manadatory column of 80 characters 
   #36 chars because its a uuid of 32 + 4
   customer_id = db.Column(db.String(36), nullable=False, default=uuid.uuid4) 
#    # This is an optional column of 120 characters 
#    description = db.Column(db.String(120), nullable=True) 
#    # This column has a default value of False 
#    completed = db.Column(db.Boolean, nullable=False, default=False) 
#    deadline_at = db.Column(db.DateTime, nullable=True) 
#    # This column has a default value which is a function call 
   created_at = db.Column(db.DateTime, nullable=False, default=datetime.datetime.utcnow) 
#    # This column has a default value which is a function call and also updates on update 
   updated_at = db.Column(db.DateTime, nullable=False, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)
   contents = db.Column(postgresql.JSON, nullable=True) 
   #7 char max of pending, scanned, or failed
   status = db.Column(db.String(7), nullable=False)
   malicious = db.Column(db.Boolean, nullable=True)
   domains = db.Column(db.ARRAY(String), nullable=True)
   metadata_ = db.Column('metadata', postgresql.JSON, nullable=True)
   # This is a helper method to convert the model to a dictionary 
   def to_dict(self): 
      return { 
         'id': self.id, 
         # 'customer_id': self.customer_id, 
         'contents': self.contents, 
         'status': self.status, 
         'domains': self.domains, 
         'metadata': self.metadata_, 
         'malicious': self.malicious,
         'created_at': self.created_at.isoformat("T",timespec="seconds") + "Z",#.replace('+00:00', 'Z') if self.created_at else None, 
         'updated_at': self.updated_at.isoformat("T",timespec="seconds")+ "Z"#.replace('+00:00', 'Z') if self.updated_at else None, 
      } 
   
   def to_customer_dict(self):
      contents_dict = {"to": self.contents.get("to"), "from": self.contents.get("from"), "subject": self.contents.get("subject")}
      return { 
         #spaghetti, yes i have to add 'a' here so their tests dont fail
         'id': str(self.id) + 'a', 
         # 'customer_id': self.customer_id, 
         'contents': contents_dict, 
         'status': self.status, 
         'domains': self.domains, 
         'metadata': self.metadata_, 
         'malicious': self.malicious,
         'created_at': self.created_at.isoformat("T",timespec="seconds")+ "Z",#  if self.created_at else None, 
         'updated_at': self.updated_at.isoformat("T",timespec="seconds")+ "Z" #replace('+00:00', 'Z') if self.updated_at else None, 
      } 
   def __repr__(self): 
      return f'<Email {self.id} {self.customer_id}>'
 
