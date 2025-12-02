import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from config import settings
import logging
import asyncio
from functools import partial
from typing import Optional, List, Dict, Any

logger = logging.getLogger(__name__)

@contextmanager
def get_db_connection():
    conn = psycopg2.connect(settings.DATABASE_URL)
    try:
        yield conn
    finally:
        conn.close()

@contextmanager
def get_db_cursor(commit=True):
    with get_db_connection() as conn:
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            yield cursor
            if commit:
                conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()

async def run_in_executor(func, *args, **kwargs):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, partial(func, *args, **kwargs))

def _get_user_by_phone(phone: str) -> Optional[dict]:
    with get_db_cursor(commit=False) as cur:
        cur.execute("SELECT * FROM users WHERE phone = %s", (phone,))
        result = cur.fetchone()
        return dict(result) if result else None

async def get_user_by_phone(phone: str) -> Optional[dict]:
    return await run_in_executor(_get_user_by_phone, phone)

def _get_user_by_id(user_id: str) -> Optional[dict]:
    with get_db_cursor(commit=False) as cur:
        cur.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        result = cur.fetchone()
        return dict(result) if result else None

async def get_user_by_id(user_id: str) -> Optional[dict]:
    return await run_in_executor(_get_user_by_id, user_id)

def _create_user(phone: str, password_hash: str, nickname: str = None) -> dict:
    with get_db_cursor() as cur:
        cur.execute(
            """INSERT INTO users (phone, password_hash, nickname) 
               VALUES (%s, %s, %s) RETURNING *""",
            (phone, password_hash, nickname or f"用户{phone[-4:]}")
        )
        return dict(cur.fetchone())

async def create_user(phone: str, password_hash: str, nickname: str = None) -> dict:
    return await run_in_executor(_create_user, phone, password_hash, nickname)

def _get_pets_by_user(user_id: str) -> List[dict]:
    with get_db_cursor(commit=False) as cur:
        cur.execute("SELECT * FROM pets WHERE user_id = %s ORDER BY is_primary DESC, created_at DESC", (user_id,))
        return [dict(row) for row in cur.fetchall()]

async def get_pets_by_user(user_id: str) -> List[dict]:
    return await run_in_executor(_get_pets_by_user, user_id)

def _get_pet_by_id(pet_id: str, user_id: str) -> Optional[dict]:
    with get_db_cursor(commit=False) as cur:
        cur.execute("SELECT * FROM pets WHERE id = %s AND user_id = %s", (pet_id, user_id))
        result = cur.fetchone()
        return dict(result) if result else None

async def get_pet_by_id(pet_id: str, user_id: str) -> Optional[dict]:
    return await run_in_executor(_get_pet_by_id, pet_id, user_id)

def _create_pet(user_id: str, data: dict) -> dict:
    with get_db_cursor() as cur:
        cur.execute(
            """INSERT INTO pets (user_id, name, species, breed, gender, birthday, weight, is_primary)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING *""",
            (user_id, data['name'], data['species'], data.get('breed'), 
             data.get('gender'), data.get('birthday'), data.get('weight'), 
             data.get('is_primary', False))
        )
        return dict(cur.fetchone())

async def create_pet(user_id: str, data: dict) -> dict:
    return await run_in_executor(_create_pet, user_id, data)

def _update_pet(pet_id: str, user_id: str, data: dict) -> Optional[dict]:
    with get_db_cursor() as cur:
        set_clause = ", ".join([f"{k} = %s" for k in data.keys()])
        values = list(data.values()) + [pet_id, user_id]
        cur.execute(
            f"UPDATE pets SET {set_clause}, updated_at = NOW() WHERE id = %s AND user_id = %s RETURNING *",
            values
        )
        result = cur.fetchone()
        return dict(result) if result else None

async def update_pet(pet_id: str, user_id: str, data: dict) -> Optional[dict]:
    return await run_in_executor(_update_pet, pet_id, user_id, data)

def _delete_pet(pet_id: str, user_id: str) -> bool:
    with get_db_cursor() as cur:
        cur.execute("DELETE FROM pets WHERE id = %s AND user_id = %s RETURNING id", (pet_id, user_id))
        return cur.fetchone() is not None

async def delete_pet(pet_id: str, user_id: str) -> bool:
    return await run_in_executor(_delete_pet, pet_id, user_id)

def _set_pet_primary(pet_id: str, user_id: str) -> bool:
    with get_db_cursor() as cur:
        cur.execute("UPDATE pets SET is_primary = false WHERE user_id = %s", (user_id,))
        cur.execute("UPDATE pets SET is_primary = true WHERE id = %s AND user_id = %s RETURNING id", (pet_id, user_id))
        return cur.fetchone() is not None

async def set_pet_primary(pet_id: str, user_id: str) -> bool:
    return await run_in_executor(_set_pet_primary, pet_id, user_id)

def _get_tasks_by_pet(pet_id: str, task_date: str = None) -> List[dict]:
    with get_db_cursor(commit=False) as cur:
        if task_date:
            cur.execute(
                "SELECT * FROM tasks WHERE pet_id = %s AND DATE(created_at) = %s ORDER BY scheduled_time, created_at",
                (pet_id, task_date)
            )
        else:
            cur.execute(
                "SELECT * FROM tasks WHERE pet_id = %s AND DATE(created_at) = CURRENT_DATE ORDER BY scheduled_time, created_at",
                (pet_id,)
            )
        return [dict(row) for row in cur.fetchall()]

async def get_tasks_by_pet(pet_id: str, task_date: str = None) -> List[dict]:
    return await run_in_executor(_get_tasks_by_pet, pet_id, task_date)

def _create_task(pet_id: str, data: dict) -> dict:
    with get_db_cursor() as cur:
        cur.execute(
            """INSERT INTO tasks (pet_id, type, title, scheduled_time, description)
               VALUES (%s, %s, %s, %s, %s) RETURNING *""",
            (pet_id, data['type'], data['title'], data.get('scheduled_time'), data.get('description'))
        )
        return dict(cur.fetchone())

async def create_task(pet_id: str, data: dict) -> dict:
    return await run_in_executor(_create_task, pet_id, data)

def _update_task(task_id: str, pet_id: str, data: dict) -> Optional[dict]:
    with get_db_cursor() as cur:
        set_clause = ", ".join([f"{k} = %s" for k in data.keys()])
        values = list(data.values()) + [task_id, pet_id]
        cur.execute(
            f"UPDATE tasks SET {set_clause}, updated_at = NOW() WHERE id = %s AND pet_id = %s RETURNING *",
            values
        )
        result = cur.fetchone()
        return dict(result) if result else None

async def update_task(task_id: str, pet_id: str, data: dict) -> Optional[dict]:
    return await run_in_executor(_update_task, task_id, pet_id, data)

def _toggle_task(task_id: str, pet_id: str) -> Optional[dict]:
    with get_db_cursor() as cur:
        cur.execute(
            """UPDATE tasks 
               SET is_completed = NOT is_completed, 
                   completed_at = CASE WHEN is_completed THEN NULL ELSE NOW() END,
                   updated_at = NOW()
               WHERE id = %s AND pet_id = %s RETURNING is_completed""",
            (task_id, pet_id)
        )
        result = cur.fetchone()
        return dict(result) if result else None

async def toggle_task(task_id: str, pet_id: str) -> Optional[dict]:
    return await run_in_executor(_toggle_task, task_id, pet_id)

def _delete_task(task_id: str, pet_id: str) -> bool:
    with get_db_cursor() as cur:
        cur.execute("DELETE FROM tasks WHERE id = %s AND pet_id = %s RETURNING id", (task_id, pet_id))
        return cur.fetchone() is not None

async def delete_task(task_id: str, pet_id: str) -> bool:
    return await run_in_executor(_delete_task, task_id, pet_id)

def _get_health_records_by_pet(pet_id: str, page: int = 1, limit: int = 20) -> tuple:
    with get_db_cursor(commit=False) as cur:
        offset = (page - 1) * limit
        cur.execute("SELECT COUNT(*) as total FROM health_records WHERE pet_id = %s", (pet_id,))
        total = cur.fetchone()['total']
        cur.execute(
            "SELECT * FROM health_records WHERE pet_id = %s ORDER BY record_date DESC LIMIT %s OFFSET %s",
            (pet_id, limit, offset)
        )
        records = [dict(row) for row in cur.fetchall()]
        return records, total

async def get_health_records_by_pet(pet_id: str, page: int = 1, limit: int = 20) -> tuple:
    return await run_in_executor(_get_health_records_by_pet, pet_id, page, limit)

def _create_health_record(pet_id: str, data: dict) -> dict:
    with get_db_cursor() as cur:
        cur.execute(
            """INSERT INTO health_records (pet_id, type, title, record_date, hospital_name, doctor_name, notes, next_visit_date)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING *""",
            (pet_id, data['type'], data['title'], data['record_date'], 
             data.get('hospital_name'), data.get('doctor_name'), data.get('notes'), data.get('next_visit_date'))
        )
        return dict(cur.fetchone())

async def create_health_record(pet_id: str, data: dict) -> dict:
    return await run_in_executor(_create_health_record, pet_id, data)

def _update_health_record(record_id: str, pet_id: str, data: dict) -> Optional[dict]:
    with get_db_cursor() as cur:
        set_clause = ", ".join([f"{k} = %s" for k in data.keys()])
        values = list(data.values()) + [record_id, pet_id]
        cur.execute(
            f"UPDATE health_records SET {set_clause}, updated_at = NOW() WHERE id = %s AND pet_id = %s RETURNING *",
            values
        )
        result = cur.fetchone()
        return dict(result) if result else None

async def update_health_record(record_id: str, pet_id: str, data: dict) -> Optional[dict]:
    return await run_in_executor(_update_health_record, record_id, pet_id, data)

def _delete_health_record(record_id: str, pet_id: str) -> bool:
    with get_db_cursor() as cur:
        cur.execute("DELETE FROM health_records WHERE id = %s AND pet_id = %s RETURNING id", (record_id, pet_id))
        return cur.fetchone() is not None

async def delete_health_record(record_id: str, pet_id: str) -> bool:
    return await run_in_executor(_delete_health_record, record_id, pet_id)

def _get_plans_by_pet(pet_id: str, status: str = None) -> List[dict]:
    with get_db_cursor(commit=False) as cur:
        if status:
            cur.execute(
                "SELECT * FROM plans WHERE pet_id = %s AND status = %s ORDER BY created_at DESC",
                (pet_id, status)
            )
        else:
            cur.execute("SELECT * FROM plans WHERE pet_id = %s ORDER BY created_at DESC", (pet_id,))
        plans = [dict(row) for row in cur.fetchall()]
        for plan in plans:
            cur.execute("SELECT * FROM plan_tasks WHERE plan_id = %s ORDER BY day_number, sort_order", (plan['id'],))
            plan['tasks'] = [dict(row) for row in cur.fetchall()]
        return plans

async def get_plans_by_pet(pet_id: str, status: str = None) -> List[dict]:
    return await run_in_executor(_get_plans_by_pet, pet_id, status)

def _create_plan(pet_id: str, data: dict) -> dict:
    with get_db_cursor() as cur:
        goals_str = ",".join(data.get('goals', [])) if data.get('goals') else None
        cur.execute(
            """INSERT INTO plans (pet_id, type, title, description, goals, notes, duration_days, start_date, end_date)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING *""",
            (pet_id, data['type'], data['title'], data.get('description'), goals_str,
             data.get('notes'), data['duration_days'], data['start_date'], data['end_date'])
        )
        return dict(cur.fetchone())

async def create_plan(pet_id: str, data: dict) -> dict:
    return await run_in_executor(_create_plan, pet_id, data)

def _create_plan_tasks(plan_id: str, tasks: list) -> List[dict]:
    with get_db_cursor() as cur:
        created_tasks = []
        for i, task in enumerate(tasks):
            cur.execute(
                """INSERT INTO plan_tasks (plan_id, day_number, title, description, sort_order)
                   VALUES (%s, %s, %s, %s, %s) RETURNING *""",
                (plan_id, task['day'], task['title'], task.get('description'), i)
            )
            created_tasks.append(dict(cur.fetchone()))
        return created_tasks

async def create_plan_tasks(plan_id: str, tasks: list) -> List[dict]:
    return await run_in_executor(_create_plan_tasks, plan_id, tasks)

def _toggle_plan_task(task_id: str, plan_id: str) -> Optional[dict]:
    with get_db_cursor() as cur:
        cur.execute(
            """UPDATE plan_tasks 
               SET is_completed = NOT is_completed, 
                   completed_at = CASE WHEN is_completed THEN NULL ELSE NOW() END
               WHERE id = %s AND plan_id = %s RETURNING is_completed""",
            (task_id, plan_id)
        )
        result = cur.fetchone()
        if result:
            cur.execute(
                """UPDATE plans SET progress = (
                    SELECT ROUND(COUNT(*) FILTER (WHERE is_completed) * 100.0 / COUNT(*))
                    FROM plan_tasks WHERE plan_id = %s
                   ), updated_at = NOW() WHERE id = %s""",
                (plan_id, plan_id)
            )
        return dict(result) if result else None

async def toggle_plan_task(task_id: str, plan_id: str) -> Optional[dict]:
    return await run_in_executor(_toggle_plan_task, task_id, plan_id)

def _cancel_plan(plan_id: str, pet_id: str) -> bool:
    with get_db_cursor() as cur:
        cur.execute(
            "UPDATE plans SET status = 'cancelled', updated_at = NOW() WHERE id = %s AND pet_id = %s RETURNING id",
            (plan_id, pet_id)
        )
        return cur.fetchone() is not None

async def cancel_plan(plan_id: str, pet_id: str) -> bool:
    return await run_in_executor(_cancel_plan, plan_id, pet_id)

def _get_articles(category: str = None, page: int = 1, limit: int = 10) -> List[dict]:
    with get_db_cursor(commit=False) as cur:
        offset = (page - 1) * limit
        if category:
            cur.execute(
                "SELECT * FROM articles WHERE category = %s AND is_published = true ORDER BY created_at DESC LIMIT %s OFFSET %s",
                (category, limit, offset)
            )
        else:
            cur.execute(
                "SELECT * FROM articles WHERE is_published = true ORDER BY created_at DESC LIMIT %s OFFSET %s",
                (limit, offset)
            )
        return [dict(row) for row in cur.fetchall()]

async def get_articles(category: str = None, page: int = 1, limit: int = 10) -> List[dict]:
    return await run_in_executor(_get_articles, category, page, limit)

def _get_article_by_id(article_id: str) -> Optional[dict]:
    with get_db_cursor(commit=False) as cur:
        cur.execute("SELECT * FROM articles WHERE id = %s AND is_published = true", (article_id,))
        result = cur.fetchone()
        return dict(result) if result else None

async def get_article_by_id(article_id: str) -> Optional[dict]:
    return await run_in_executor(_get_article_by_id, article_id)
