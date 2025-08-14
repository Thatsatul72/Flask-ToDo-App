from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Task

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.get('/tasks')
@jwt_required()
def list_tasks():
    user_id = get_jwt_identity()
    status = request.args.get('status')
    q = Task.query.filter_by(user_id=user_id)
    if status in {'pending', 'completed'}:
        q = q.filter_by(status=status)
    tasks = q.order_by(Task.created_at.desc()).all()
    return jsonify([t.to_dict() for t in tasks])

@api_bp.post('/tasks')
@jwt_required()
def create_task():
    user_id = get_jwt_identity()
    data = request.get_json() or {}
    title = (data.get('title') or '').strip()
    description = (data.get('description') or '').strip() or None
    if not title:
        return jsonify({'error': 'title is required'}), 400
    task = Task(title=title, description=description, user_id=user_id)
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201

@api_bp.get('/tasks/<int:task_id>')
@jwt_required()
def get_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    if not task:
        return jsonify({'error': 'task not found'}), 404
    return jsonify(task.to_dict())

@api_bp.put('/tasks/<int:task_id>')
@jwt_required()
def update_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    if not task:
        return jsonify({'error': 'task not found'}), 404
    data = request.get_json() or {}
    title = data.get('title')
    description = data.get('description')
    status = data.get('status')
    if title is not None:
        task.title = title.strip() or task.title
    if description is not None:
        task.description = description.strip() or None
    if status in {'pending', 'completed'}:
        task.status = status
    db.session.commit()
    return jsonify(task.to_dict())

@api_bp.delete('/tasks/<int:task_id>')
@jwt_required()
def delete_task(task_id):
    user_id = get_jwt_identity()
    task = Task.query.filter_by(id=task_id, user_id=user_id).first()
    if not task:
        return jsonify({'error': 'task not found'}), 404
    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'deleted'})
