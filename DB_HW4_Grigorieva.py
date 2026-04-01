import psycopg2


def create_db(conn):
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS clients (
        id SERIAL PRIMARY KEY,
        first_name TEXT,
        last_name TEXT,
        email TEXT UNIQUE
    );
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS phones (
        id SERIAL PRIMARY KEY,
        client_id INTEGER REFERENCES clients(id) ON DELETE CASCADE,
        phone TEXT
    );
    """)

    conn.commit()


def add_client(conn, first_name, last_name, email, phones=None):
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO clients (first_name, last_name, email)
        VALUES (%s, %s, %s)
        RETURNING id;
    """, (first_name, last_name, email))

    client_id = cur.fetchone()[0]

    if phones:
        for phone in phones:
            cur.execute("""
                INSERT INTO phones (client_id, phone)
                VALUES (%s, %s);
            """, (client_id, phone))

    conn.commit()
    return client_id


def add_phone(conn, client_id, phone):
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO phones (client_id, phone)
        VALUES (%s, %s);
    """, (client_id, phone))

    conn.commit()


def change_client(conn, client_id, first_name=None, last_name=None, email=None):
    cur = conn.cursor()

    if first_name:
        cur.execute("UPDATE clients SET first_name=%s WHERE id=%s;", (first_name, client_id))
    if last_name:
        cur.execute("UPDATE clients SET last_name=%s WHERE id=%s;", (last_name, client_id))
    if email:
        cur.execute("UPDATE clients SET email=%s WHERE id=%s;", (email, client_id))

    conn.commit()


def delete_phone(conn, client_id, phone):
    cur = conn.cursor()

    cur.execute("""
        DELETE FROM phones
        WHERE client_id=%s AND phone=%s;
    """, (client_id, phone))

    conn.commit()


def delete_client(conn, client_id):
    cur = conn.cursor()

    cur.execute("DELETE FROM clients WHERE id=%s;", (client_id,))

    conn.commit()


def find_client(conn, first_name=None, last_name=None, email=None, phone=None):
    cur = conn.cursor()

    query = """
    SELECT c.id, c.first_name, c.last_name, c.email, p.phone
    FROM clients c
    LEFT JOIN phones p ON c.id = p.client_id
    WHERE 1=1
    """

    params = []

    if first_name:
        query += " AND c.first_name=%s"
        params.append(first_name)
    if last_name:
        query += " AND c.last_name=%s"
        params.append(last_name)
    if email:
        query += " AND c.email=%s"
        params.append(email)
    if phone:
        query += " AND p.phone=%s"
        params.append(phone)

    cur.execute(query, params)

    return cur.fetchall()


# подключение
conn = psycopg2.connect(
    database="clients_db",
    user="postgres",
    password="postgres"
)

create_db(conn)

conn.close()