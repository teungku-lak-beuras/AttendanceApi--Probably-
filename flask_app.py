import base64
import sqlite3
import sys
import traceback
from datetime import datetime, timezone, timedelta
from flask import Flask, request, jsonify

ADMIN_USERNAME = "mahmoud"
ADMIN_PASSWORD = "mahmoud"
DATA_PATH = ""
DATABASE_PATH = ""

if sys.platform == "win32":
    DATA_PATH = "./"
    DATABASE_PATH = DATA_PATH + "database.db"

    #print(db_get_attendance_by_parent("mahmoud"))
    #db_insert_dummy_data()
    #db_get_parent("mahmoud", "mahmoud")
else:
    DATA_PATH = "/home/erwintampan/mysite/data/"
    DATABASE_PATH = DATA_PATH + "database.db"

app = Flask(__name__)
database_message = "No message yet."

# =============================================================================
# Local functions.
# =============================================================================
def db_get_parents():
    conn = None
    result = []
    global database_message

    try:
        # Hubungkan ke database.
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # Buat tabel baru jika tidak ada lalu baca semua isinya.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parents (
                username TEXT PRIMARY KEY,
                password TEXT NOT NULL
            )
        """)
        conn.commit()
        cursor.execute("SELECT * FROM parents")

        result = cursor.fetchall()
    except sqlite3.Error:
        # Simpan pesan error ke variabel global database_message.
        database_message = traceback.format_exc()
    finally:
        # Putuskan hubungan dengan database untuk menghemat sumber daya.
        if conn:
            conn.close()
        return result

def db_get_parent(username: str, password: str):
    conn = None
    global database_message

    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        db_get_parents()

        cursor.execute("""
            SELECT * FROM parents WHERE username = ? AND password = ?
        """, (username, password))
        if cursor.fetchone():
            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                database_message = "Login sebagai admin."

                return 2
            else:
                database_message = "Login berhasil."

                return 0
        else:
            database_message = "Username atau password salah."

            return 1
    except sqlite3.Error:
        database_message = traceback.format_exc()

        return 1
    finally:
        print(database_message)
        if conn:
            conn.close()

def db_get_children():
    conn = None
    result = []
    global database_message

    try:
        # Hubungkan ke database.
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # Buat tabel baru jika tidak ada lalu baca semua isinya.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS children (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nisn TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                gender TEXT NOT NULL,
                class TEXT NOT NULL,
                photo_1 BLOB,
                photo_2 BLOB,
                photo_3 BLOB,
                photo_4 BLOB,
                photo_5 BLOB
            )
        """)
        conn.commit()
        cursor.execute("SELECT * FROM children")

        result = cursor.fetchall()
    except sqlite3.Error:
        database_message = traceback.format_exc()
    finally:
        # Putuskan hubungan dengan database untuk menghemat sumber daya.
        if conn:
            conn.close()
        return result

def db_get_children_nisn(id: int):
    conn = None
    result = ""
    global database_message

    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        db_get_children()

        cursor.execute("""
            SELECT nisn FROM children WHERE id = ?
        """, (id,))

        row = cursor.fetchone()

        if row:
            database_message = "NISN ditemukan."

            result = str(row[0])
        else:
            database_message = "NISN tidak ditemukan atau belum dibuat."
    except sqlite3.Error:
        database_message = traceback.format_exc()
    finally:
        print(database_message)
        if conn:
            conn.close()
        return result

def db_get_child_class(nisn: str):
    conn = None
    result = ""
    global database_message

    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT class FROM children WHERE nisn = ?", (nisn,))
        row = cursor.fetchone()

        if row:
            result = row[0]
            database_message = "Kelas anak ditemukan."
        else:
            database_message = "Kelas anak tidak ditemukan."
    except sqlite3.Error:
        database_message = traceback.format_exc()
    finally:
        print(database_message)
        if conn:
            conn.close()
        return result

def db_get_parent_children():
    conn = None
    result = []
    global database_message

    try:
        # Hubungkan ke database.
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # Buat tabel baru jika tidak ada lalu baca semua isinya.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parent_children (
                parent_username TEXT,
                child_nisn TEXT,
                PRIMARY KEY (parent_username, child_nisn),
                FOREIGN KEY (parent_username) REFERENCES parents(username),
                FOREIGN KEY (child_nisn) REFERENCES children(nisn)
            )
        """)
        conn.commit()
        cursor.execute("SELECT * FROM parent_children")

        result = cursor.fetchall()
    except sqlite3.Error:
        database_message = traceback.format_exc()
    finally:
        # Putuskan hubungan dengan database untuk menghemat sumber daya.
        if conn:
            conn.close()
        return result

def db_get_parents_children(username: str):
    conn   = None
    result = []
    global database_message

    try:
        conn   = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # Pastikan tabel parent_children dan children sudah ada
        db_get_parent_children()
        db_get_children()

        # Ambil semua NISN anak yang terhubung dengan username
        cursor.execute("""
            SELECT c.id, c.nisn, c.name, c.gender, c.photo_1
              FROM children AS c
              JOIN parent_children AS pc
                ON c.nisn = pc.child_nisn
             WHERE pc.parent_username = ?
        """, (username,))

        rows = cursor.fetchall()
        if rows:
            # Kembalikan list tuple (id, nisn, name, gender)
            result = rows
            database_message = f"Ditemukan {len(rows)} anak untuk '{username}'."
        else:
            database_message = f"Tidak ada anak tercatat untuk {username}."
    except sqlite3.Error:
        database_message = traceback.format_exc()
    finally:
        print(database_message)
        if conn:
            conn.close()
        return result

def db_get_attendance():
    conn = None
    result = []
    global database_message

    try:
        # Hubungkan ke database.
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # Buat tabel baru jika tidak ada lalu baca semua isinya.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                day TEXT NOT NULL,
                time TEXT NOT NULL,
                child_nisn TEXT NOT NULL,
                status TEXT,
                photo BLOB,
                PRIMARY KEY (day, child_nisn),
                FOREIGN KEY (child_nisn) REFERENCES children(nisn)
            )
        """)
        conn.commit()
        cursor.execute("SELECT * FROM attendance")

        result = cursor.fetchall()
    except sqlite3.Error:
        database_message = traceback.format_exc()
    finally:
        # Putuskan hubungan dengan database untuk menghemat sumber daya.
        if conn:
            conn.close()
        return result

def db_get_attendance_by_parent(username: str):
    conn = None
    result = []
    global database_message

    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        db_get_parent_children()

        cursor.execute("""
            SELECT child_nisn FROM parent_children
                WHERE parent_username = ?
        """, (username,))

        rows = cursor.fetchall()
        rows_valid = False

        # Cek apakah orang tua punya paling tidak 1 anak.
        for i in rows:
            if i[0] is not None:
                rows_valid = True
                break

        if rows and rows_valid:
            for i in rows:
                child_nisn = i[0]

                cursor.execute("""
                    SELECT * FROM attendance
                        WHERE child_nisn = ?
                        ORDER BY day DESC
                """, (child_nisn,))

                records = cursor.fetchall()
                result.extend(records)

            database_message = "Absensi anak berhasil diambil."
        else:
            database_message = "Orang tua tidak punya anak."
    except sqlite3.Error:
        database_message = traceback.format_exc()
    finally:
        print(database_message)
        if conn:
            conn.close()
        return result

def db_insert_attendance(child_nisn: str, file: bytes):
    conn = None
    global database_message

    # Catat tanggal dan jam hari ini GMT +7 yaitu WIB.
    gmt_7 = datetime.now(timezone(timedelta(hours=7)))
    day = gmt_7.strftime("%Y-%m-%d")
    time = gmt_7.strftime("%H:%M:%S")

    # Ambil tabel kehadiran dan daftar anak.
    attendance = db_get_attendance()
    children = db_get_children()

    # Apakah hari ini sudah ditambahkan ke tabel?
    today_exists = False
    for i in attendance:
        if i[0] == day:
            today_exists = True
            break

    try:
        # Hubungkan ke database.
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # File kosong.
        if not file:
            database_message = "File foto tidak boleh kosong."

            return 1

        # Lebih besar dari 1 MB.
        if len(file) > 1048576:
            database_message = "Ukuran file tidak boleh lebih dari 1 MB."

            return 1

        # Magic byte tidak sama dengan magic byte JPG.
        if not file.startswith(b"\xff\xd8\xff"):
            database_message = "Tipe file harusnya JPG."

            return 1

        # Jika hari ini belum tercatat, buat semua anak menjadi tidak hadir.
        if not today_exists:
            for i in children:
                cursor.execute("""
                    INSERT INTO attendance (
                        day, time, child_nisn, status, photo
                    ) VALUES (?, ?, ?, ?, ?)
                """, (day, time, i[1], "Tidak hadir", None))
            conn.commit()

        cursor.execute("""
            SELECT status FROM attendance WHERE day = ? AND child_nisn = ?
        """, (day, child_nisn))
        row = cursor.fetchone()

        if row:
            # Cek apakah anak sudah hadir hari ini.
            if row[0] == "Hadir":
                database_message = "Anak sudah hadir, tidak mencatat lagi."

                return 1
            # Ubah status anak dari parameter child_nisn menjadi hadir.
            else:
                cursor.execute("""
                    UPDATE attendance
                        SET status = ?, time = ?, photo = ?
                        WHERE day = ? AND child_nisn = ?
                """, ("Hadir", time, file, day, child_nisn))
                conn.commit()

                database_message = "Kehadiran anak sudah dicatat."

                return 0
        else:
            # Anak tidak ditemukan. Kemungkinan baru diregister.
            database_message = "Kehadiran anak yang baru diregister sudah dicatat."

            cursor.execute("""
                INSERT INTO attendance (day, time, child_nisn, status, photo)
                VALUES (?, ?, ?, ?, ?)
            """, (day, time, child_nisn, "Hadir", file))
            conn.commit()

            return 0
    except sqlite3.Error:
        database_message = traceback.format_exc()

        return 1
    finally:
        print(database_message)
        # Putuskan hubungan dengan database untuk menghemat sumber daya.
        if conn:
            conn.close()

def db_insert_parent(username: str, password: str):
    conn = None
    global database_message

    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        db_get_parents()
        cursor.execute(
            "SELECT username FROM parents WHERE username = ?",
            (username,)
        )
        if cursor.fetchone():
            database_message = "Username sudah digunakan."
            return 1

        cursor.execute(
            "INSERT INTO parents (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()

        database_message = "Orang tua ditambahkan."

        return 0
    except sqlite3.Error:
        database_message = traceback.format_exc()

        return 1
    finally:
        print(database_message)
        if conn:
            conn.close()

def db_insert_child(
    nisn: str,
    name: str,
    gender: str,
    class_: str,
    photo_1: bytes = bytes(),
    photo_2: bytes = bytes(),
    photo_3: bytes = bytes(),
    photo_4: bytes = bytes(),
    photo_5: bytes = bytes()
):
    conn = None
    global database_message

    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        # Cek apakah anak sudah terdaftar.
        db_get_children()
        cursor.execute(
            "SELECT id FROM children WHERE nisn = ?",
            (nisn,)
        )
        if cursor.fetchone():
            database_message = "Anak dengan NISN itu sudah terdaftar, tidak mendaftarkan lagi."
            return 1

        cursor.execute("""
            INSERT INTO children (
                nisn, name, gender, class, photo_1, photo_2, photo_3, photo_4, photo_5
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (nisn, name, gender, class_, photo_1, photo_2, photo_3, photo_4, photo_5))
        child_id = cursor.lastrowid
        conn.commit()

        database_message = f"Anak dengan id {child_id} ditambahkan."

        return 0
    except sqlite3.Error:
        database_message = traceback.format_exc()

        return 1
    finally:
        print(database_message)
        if conn:
            conn.close()

def db_insert_parent_children(username: str, child_nisn: str):
    conn = None
    global database_message

    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.cursor()

        parents = db_get_parents()
        children = db_get_children()

        username_valid = False
        for i in parents:
            if i[0] == username:
                username_valid = True
                break

        if not username_valid:
            database_message = "Username tidak ditemukan."
            return 1

        child_nisn_valid = False
        for i in children:
            if i[1] == child_nisn:
                child_nisn_valid = True
                break

        if not child_nisn_valid:
            database_message = "NISN tidak ditemukan."
            return 1

        db_get_parent_children()

        # Cek apakah anak sudah terdaftar pada orang tua.
        cursor.execute("""
            SELECT * FROM parent_children
                WHERE parent_username = ? AND child_nisn = ?
        """, (username, child_nisn))
        if cursor.fetchone():
            database_message = "Anak sudah tercatat pada orang tua, tidak mencatat lagi."
            return 1

        cursor.execute("""
            INSERT INTO parent_children (
                parent_username, child_nisn
            ) VALUES (?, ?)
        """, (username, child_nisn))
        conn.commit()

        database_message = "Relasi anak ditambahkan."

        return 0
    except sqlite3.Error:
        database_message = traceback.format_exc()

        return 1
    finally:
        print(database_message)
        if conn:
            conn.close()

def db_insert_dummy_data():
    db_insert_parent("mahmoud", "mahmoud")
# =============================================================================

# =============================================================================
# API functions.
# =============================================================================
@app.route("/login", methods=["POST"])
def api_login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username atau password wajib diisi."
        }), 400

    result = db_get_parent(username, password)

    if result == 0:
        return jsonify({
            "success": True,
            "message": database_message
        }), 200
    elif result == 2:
        return jsonify({
            "success": True,
            "message": database_message
        }), 200
    else:
        return jsonify({
            "success": False,
            "message": database_message
        }), 401

@app.route("/attend", methods=["GET", "POST"])
def api_attend():
    if request.method == "GET":
        try:
            db_data = db_get_attendance()
            data = []

            for i in db_data:
                photo_base64 = None

                if i[4]:
                    photo_base64 = base64.b64encode(i[4]).decode("utf-8")
                child_class = db_get_child_class(str(i[2]))
                data.append({
                    "day": str(i[0]),
                    "time": str(i[1]),
                    "child_nisn": str(i[2]),
                    "child_class": child_class,
                    "status": str(i[3]),
                    "photo": photo_base64
                })
            return jsonify({
                "success": True,
                "message": "Berhasil mengambil absensi siswa.",
                "data": data
            }), 200
        except Exception:
            print(traceback.format_exc())
            return jsonify({
                "success": False,
                "message": traceback.format_exc(),
                "data": []
            }), 500
    elif request.method == "POST":
        child_id = 0
        photo = None

        try:
            # Ambil data dari multipart/form-data
            data_id = request.form.get("id")
            data_photo = request.files.get("photo")

            # Cek apakah ID atau foto anak ada.
            if not data_id or not data_photo:
                return jsonify({
                    "success": False,
                    "message": "ID anak dan foto wajib diisi."
                }), 400

            # Cek apakah foto dapat terbaca.
            if not hasattr(data_photo, "read"):
                return jsonify({
                    "success": False,
                    "message": "Foto korup."
                }), 400

            # Cek apakah ID bisa dikonversi ke angka.
            try:
                child_id = int(data_id)
            except ValueError:
                return jsonify({
                    "success": False,
                    "message": "ID harus berupa angka."
                }), 400

            # Cek apakah NISN anak berdasarkan ID ada di database.
            child_nisn = db_get_children_nisn(child_id)

            if not child_nisn:
                return jsonify({
                    "success": False,
                    "message": database_message
                }), 404

            photo = data_photo.read()
            result = db_insert_attendance(child_nisn, photo)

            if result == 0:
                return jsonify({
                    "success": True,
                    "message": database_message
                }), 200
            else:
                return jsonify({
                    "success": False,
                    "message": database_message
                }), 400
        except Exception:
            return jsonify({
                "success": False,
                "message": traceback.format_exc()
            }), 500
    else:
        return jsonify({
            "success": False,
            "message": "HTTP method is not supported."
        }), 501

@app.route("/attend_by_parent", methods=["GET"])
def api_attend_by_parent():
    username = request.args.get("username")

    if not username:
        return jsonify({
            "success": False,
            "message": "Username wajib diisi.",
            "data": []
        }), 400

    try:
        children = db_get_children()
        db_data = db_get_attendance_by_parent(username)
        data = []
        nisn_to_name = {}

        if not db_data:
            return jsonify({
                "success": False,
                "message": database_message,
                "data": data
            }), 400
        for i in children:
            nisn = str(i[1])
            name = str(i[2])
            nisn_to_name[nisn] = name
        for i in db_data:
            day, time_str, nisn, status, photo = i
            name = nisn_to_name[str(nisn)]
            photo_base64 = None

            if photo:
                photo_base64 = base64.b64encode(photo).decode("utf-8")

            data.append({
                "name": name,
                "nisn": nisn,
                "day": day,
                "time": time_str,
                "status": status,
                "photo": photo_base64
            })
        return jsonify({
            "success": True,
            "message": "Berhasil mengambil data anak.",
            "data": data
        }), 200
    except Exception:
        return jsonify({
            "success": False,
            "message": traceback.format_exc(),
            "data": []
        }), 500

@app.route("/children", methods=["GET"])
def api_get_children():
    try:
        children = db_get_children()
        data = []

        for i in children:
            data.append({
                "nisn": i[1],
                "name": i[2],
                "gender": i[3],
                "photo_1": base64.b64encode(i[4]).decode("utf-8"),
                "photo_2": base64.b64encode(i[5]).decode("utf-8"),
                "photo_3": base64.b64encode(i[6]).decode("utf-8"),
                "photo_4": base64.b64encode(i[7]).decode("utf-8"),
                "photo_5": base64.b64encode(i[8]).decode("utf-8"),
                "class": i[9],
            })
        if not data:
            return jsonify({
                "success": False,
                "message": database_message,
                "data": data
            }), 404
        return jsonify({
            "success": True,
            "message": "Berhasil mengambil data anak.",
            "data": data
        }), 200
    except Exception:
        return jsonify({
            "success": False,
            "message": traceback.format_exc(),
            "data": []
        }), 500

@app.route("/parents_children", methods=["GET"])
def api_get_parents_children():
    username = request.args.get("username")

    if not username:
        return jsonify({
            "success": False,
            "message": "Nama orang tua wajib diisi.",
            "data": []
        }), 400

    try:
        children = db_get_parents_children(username)
        data = []

        if children:
            for i in children:
                photo = i[4]

                if photo:
                    photo = base64.b64encode(photo).decode("utf-8")
                data.append({
                    "nisn": i[1],
                    "name": i[2],
                    "gender": i[3],
                    "photo": photo
                })
            return jsonify({
                "success": True,
                "message": database_message,
                "data": data
            }), 200
        else:
            return jsonify({
                "success": False,
                "message": database_message,
                "data": data
            }), 404
    except Exception:
        return jsonify({
                "success": False,
                "message": traceback.format_exc(),
                "data": []
            }), 500

@app.route("/register_child", methods=["POST"])
def api_register_child():
    nisn = request.form.get("nisn")
    name = request.form.get("name")
    gender = request.form.get("gender")
    parent_username = request.form.get("parent_username")
    class_ = request.form.get("class")

    if not name or not nisn or not gender or not parent_username or not class_:
        return jsonify({
            "success": False,
            "message": "NISN, nama, gender, kelas, dan nama orang tua anak wajib diisi semua."
        }), 400

    parents = db_get_parents()
    parent_exists = False

    for i in parents:
        if i[0] == parent_username:
            parent_exists = True
            break
    if not parent_exists:
        return jsonify({
            "success": False,
            "message": f"Orang tua dengan nama {parent_username} tidak ada."
        }), 404

    photos = []
    for i in range(1, 6):
        photo = request.files.get(f"photo_{i}")

        if photo and hasattr(photo, "read"):
            data = photo.read()

            if len(data) > 1_048_576:
                return jsonify({
                    "success": False,
                    "message": "Ukuran file tidak boleh lebih dari 1 MB."
                }), 400
            if not data.startswith(b"\xff\xd8\xff"):
                return jsonify({
                    "success": False,
                    "message": "Tipe file harusnya JPG."
                }), 400
            photos.append(data)
        else:
            return jsonify({
                "success": False,
                "message": "Salah satu dari foto korup."
            }), 400

    result_a = db_insert_child(
        nisn,
        name,
        gender,
        class_,
        photos[0],
        photos[1],
        photos[2],
        photos[3],
        photos[4]
    )
    result_a_database_message = database_message
    result_b = db_insert_parent_children(parent_username, nisn)

    if result_a == 0 and result_b == 0:
        return jsonify({
            "success": True,
            "message": result_a_database_message
        }), 201
    else:
        return jsonify({
            "success": False,
            "message": database_message
        }), 400

@app.route("/register_parent", methods=["POST"])
def api_register_parent():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username dan password wajib diisi."
        }), 400

    result = db_insert_parent(username, password)

    if result == 0:
        return jsonify({
            "success": True,
            "message": database_message
        }), 201
    else:
        return jsonify({
            "success": False,
            "message": database_message
        }), 400
# =============================================================================

# 🚀 Menjalankan server Flask
if __name__ == "__main__":
    db_insert_dummy_data()
    app.run(debug=True)
