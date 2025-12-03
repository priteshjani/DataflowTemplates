from flask import Flask, render_template, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime

app = Flask(__name__)
# Use a file-based SQLite database
db_path = os.path.join(os.path.dirname(__file__), 'family.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- Models ---

class Person(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.String(20)) # Storing as string YYYY-MM-DD for simplicity
    email = db.Column(db.String(120))
    address = db.Column(db.String(200))

    # Relationships where this person is the source
    # We can access relationships via person.relationships_from (source) and person.relationships_to (target)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'dob': self.dob,
            'email': self.email,
            'address': self.address
        }

class Relationship(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    source_id = db.Column(db.Integer, db.ForeignKey('person.id'), nullable=False)
    target_id = db.Column(db.Integer, db.ForeignKey('person.id'), nullable=False)
    relation_type = db.Column(db.String(50), nullable=False) # e.g., 'Parent', 'Spouse', 'Child'

    source = db.relationship('Person', foreign_keys=[source_id], backref=db.backref('relationships_from', cascade='all, delete-orphan'))
    target = db.relationship('Person', foreign_keys=[target_id], backref=db.backref('relationships_to', cascade='all, delete-orphan'))

    def to_dict(self):
        return {
            'id': self.id,
            'source_id': self.source_id,
            'target_id': self.target_id,
            'relation_type': self.relation_type,
            'source_name': self.source.name,
            'target_name': self.target.name
        }

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')

# API: Persons

@app.route('/api/persons', methods=['GET'])
def get_persons():
    persons = Person.query.all()
    return jsonify([p.to_dict() for p in persons])

@app.route('/api/persons', methods=['POST'])
def add_person():
    data = request.json
    new_person = Person(
        name=data.get('name'),
        dob=data.get('dob'),
        email=data.get('email'),
        address=data.get('address')
    )
    db.session.add(new_person)
    db.session.commit()
    return jsonify(new_person.to_dict()), 201

@app.route('/api/persons/<int:id>', methods=['GET'])
def get_person(id):
    person = Person.query.get_or_404(id)
    # Get relationships
    relations_from = [r.to_dict() for r in person.relationships_from]
    relations_to = [r.to_dict() for r in person.relationships_to]

    data = person.to_dict()
    data['relationships'] = relations_from + relations_to
    return jsonify(data)

@app.route('/api/persons/<int:id>', methods=['PUT'])
def update_person(id):
    person = Person.query.get_or_404(id)
    data = request.json
    person.name = data.get('name', person.name)
    person.dob = data.get('dob', person.dob)
    person.email = data.get('email', person.email)
    person.address = data.get('address', person.address)
    db.session.commit()
    return jsonify(person.to_dict())

@app.route('/api/persons/<int:id>', methods=['DELETE'])
def delete_person(id):
    person = Person.query.get_or_404(id)
    db.session.delete(person)
    db.session.commit()
    return jsonify({'message': 'Deleted'})

# API: Relationships

@app.route('/api/relationships', methods=['POST'])
def add_relationship():
    data = request.json
    source_id = data.get('source_id')
    target_id = data.get('target_id')
    relation_type = data.get('relation_type')

    if not all([source_id, target_id, relation_type]):
        return jsonify({'error': 'Missing data'}), 400

    if source_id == target_id:
        return jsonify({'error': 'Cannot relate to self'}), 400

    # Check if exists
    existing = Relationship.query.filter_by(source_id=source_id, target_id=target_id, relation_type=relation_type).first()
    if existing:
         return jsonify({'error': 'Relationship already exists'}), 400

    new_rel = Relationship(source_id=source_id, target_id=target_id, relation_type=relation_type)
    db.session.add(new_rel)
    db.session.commit()
    return jsonify(new_rel.to_dict()), 201

@app.route('/api/relationships/<int:id>', methods=['DELETE'])
def delete_relationship(id):
    rel = Relationship.query.get_or_404(id)
    db.session.delete(rel)
    db.session.commit()
    return jsonify({'message': 'Deleted'})


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
