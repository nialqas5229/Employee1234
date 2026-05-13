"""
database/queries.py
───────────────────
All SQL operations — PostgreSQL via psycopg2.
Uses %(key)s parameterised queries (psycopg2 style).

DEV_MODE = True  → routes all calls to in-memory temp_demo_data.py
DEV_MODE = False → uses live PostgreSQL database
"""
from database.db_connection import get_connection
from security.password_utils import hash_password
# ══════════════════════════════════════════════════════════════
# USER / AUTH
# ══════════════════════════════════════════════════════════════

def authenticate_user(username: str, password: str):

    # Convert entered password into SHA-256 hash
    hashed_password = hash_password(password)

    sql = """
        SELECT role, full_name
        FROM users
        WHERE LOWER(username) = LOWER(%s)
          AND password = %s
    """

    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute(sql, (username.strip(), hashed_password))

        row = cur.fetchone()

        return row

    except Exception as e:
        raise RuntimeError(f"Auth query failed: {e}") from e

    finally:
        if 'cur' in locals():
            cur.close()

        if 'conn' in locals():
            conn.close()

def register_user(full_name: str, username: str, email: str,
                  password: str, role: str = "USER"):
    """Insert a new user. Raises RuntimeError on duplicate username."""
    sql = """
        INSERT INTO users(full_name, username, email, password, role)
        VALUES (%(fn)s, %(un)s, %(em)s, %(pw)s, %(rl)s)
    """
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(sql, {"fn": full_name, "un": username,
                          "em": email,    "pw": password, "rl": role})
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        raise RuntimeError(f"Registration failed: {e}") from e


# ══════════════════════════════════════════════════════════════
# EMPLOYEE CRUD
# ══════════════════════════════════════════════════════════════

def insert_employee(emp: dict):
    

    if _exists("SELECT 1 FROM employees_1 WHERE emp_id = %(v)s", emp["emp_id"]):
        raise ValueError("Employee ID already exists.")
    if _exists("SELECT 1 FROM employees_1 WHERE contact = %(v)s", emp["contact"]):
        raise ValueError("Contact number already registered.")

    sql = """
        INSERT INTO employees_1
            (emp_id, name, department, salary, contact, gender, email, address)
        VALUES
            (%(emp_id)s, %(name)s, %(department)s, %(salary)s,
             %(contact)s, %(gender)s, %(email)s, %(address)s)
    """
    _execute_dml(sql, emp)


def update_employee(emp: dict):

    sql_chk = """
        SELECT 1 FROM employees_1
        WHERE contact = %(contact)s AND emp_id <> %(emp_id)s
    """
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(sql_chk, {"contact": emp["contact"], "emp_id": emp["emp_id"]})
        if cur.fetchone():
            cur.close()
            conn.close()
            raise ValueError("Contact number already used by another employee.")
        cur.close()
        conn.close()
    except ValueError:
        raise
    except Exception as e:
        raise RuntimeError(str(e)) from e

    sql = """
        UPDATE employees_1 SET
            name       = %(name)s,
            department = %(department)s,
            salary     = %(salary)s,
            contact    = %(contact)s,
            gender     = %(gender)s,
            email      = %(email)s,
            address    = %(address)s
        WHERE emp_id   = %(emp_id)s
    """
    _execute_dml(sql, emp)


def delete_employee(emp_id: int):
 
    sql = "DELETE FROM employees_1 WHERE emp_id = %(v)s"
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(sql, {"v": emp_id})
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        raise RuntimeError(f"Delete failed: {e}") from e


def fetch_all_employees(sort_col: str = "emp_id", sort_dir: str = "ASC"):

    allowed_cols = {"emp_id", "name", "department", "salary"}
    allowed_dirs = {"ASC", "DESC"}
    col = sort_col  if sort_col  in allowed_cols else "emp_id"
    drn = sort_dir.upper() if sort_dir.upper() in allowed_dirs else "ASC"
    sql = (
        f"SELECT emp_id, name, department, salary, contact, gender, email, address "
        f"FROM employees_1 ORDER BY {col} {drn}"
    )
    return _fetch_all(sql, {})


def smart_search(filters: dict, sort_col: str = "emp_id", sort_dir: str = "ASC"):
    params = {}
    where  = []

    if filters.get("emp_id"):
        where.append("emp_id = %(emp_id)s")
        params["emp_id"] = int(filters["emp_id"])
    else:
        if filters.get("name"):
            where.append("UPPER(name) LIKE UPPER(%(name)s)")
            params["name"] = f"%{filters['name']}%"
        if filters.get("department"):
            where.append("UPPER(department) LIKE UPPER(%(department)s)")
            params["department"] = f"%{filters['department']}%"
        if filters.get("gender"):
            where.append("UPPER(gender) = UPPER(%(gender)s)")
            params["gender"] = filters["gender"]
        if filters.get("min_salary") not in (None, ""):
            where.append("salary >= %(min_sal)s")
            params["min_sal"] = float(filters["min_salary"])
        if filters.get("max_salary") not in (None, ""):
            where.append("salary <= %(max_sal)s")
            params["max_sal"] = float(filters["max_salary"])

    allowed_cols = {"emp_id", "name", "department", "salary"}
    allowed_dirs = {"ASC", "DESC"}
    col = sort_col  if sort_col  in allowed_cols else "emp_id"
    drn = sort_dir.upper() if sort_dir.upper() in allowed_dirs else "ASC"

    sql = (
        "SELECT emp_id, name, department, salary, contact, gender, email, address "
        "FROM employees_1"
    )
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += f" ORDER BY {col} {drn}"

    return _fetch_all(sql, params)


# ══════════════════════════════════════════════════════════════
# STATISTICS
# ══════════════════════════════════════════════════════════════

def get_statistics():
    stats = {}
    try:
        conn = get_connection()
        cur  = conn.cursor()

        cur.execute("""
            SELECT MAX(salary), MIN(salary), AVG(salary), SUM(salary)
            FROM employees_1
        """)
        row = cur.fetchone()
        if row and row[0] is not None:
            stats["max_salary"]   = float(row[0])
            stats["min_salary"]   = float(row[1])
            stats["avg_salary"]   = float(row[2])
            stats["total_salary"] = float(row[3])
        else:
            stats["max_salary"] = stats["min_salary"] = \
            stats["avg_salary"] = stats["total_salary"] = 0.0

        cur.execute("""
            SELECT department, COUNT(*) AS cnt
            FROM employees_1
            GROUP BY department
            ORDER BY cnt DESC
        """)
        stats["dept_counts"] = cur.fetchall()

        cur.execute("SELECT COUNT(*) FROM employees_1")
        stats["total_employees"] = cur.fetchone()[0]

        cur.close()
        conn.close()
    except Exception as e:
        raise RuntimeError(f"Statistics query failed: {e}") from e

    return stats


# ══════════════════════════════════════════════════════════════
# INTERNAL HELPERS  (PostgreSQL — not used in DEV_MODE)
# ══════════════════════════════════════════════════════════════

def _exists(sql: str, value) -> bool:
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(sql, {"v": value})
        found = cur.fetchone() is not None
        cur.close()
        conn.close()
        return found
    except Exception as e:
        raise RuntimeError(str(e)) from e


def _execute_dml(sql: str, params: dict):
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        raise RuntimeError(f"DB operation failed: {e}") from e


def _fetch_all(sql: str, params: dict) -> list:
    try:
        conn = get_connection()
        cur  = conn.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return rows
    except Exception as e:
        raise RuntimeError(f"Fetch failed: {e}") from e
