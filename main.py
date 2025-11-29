import streamlit as st
import json
import random
import string
from pathlib import Path
from datetime import datetime


# ------------ Library Class -------------

class Library:
    database = "library.json"
    data = {"books": [], "members": []}

    def __init__(self):
        # Load JSON or create a new one
        if Path(self.database).exists():
            try:
                with open(self.database, "r") as f:
                    txt = f.read().strip()
                    if txt:
                        Library.data = json.loads(txt)
            except Exception as e:
                print("Error loading JSON:", e)
        else:
            with open(self.database, "w") as f:
                json.dump(Library.data, f, indent=4)

    @staticmethod
    def gen_id(prefix="B"):
        chars = string.ascii_uppercase + string.digits
        return prefix + "-" + "".join(random.choice(chars) for _ in range(5))

    @classmethod
    def save(cls):
        try:
            with open(cls.database, "w") as f:
                json.dump(cls.data, f, indent=4)
        except Exception as e:
            print("Error saving:", e)

    # ----- Book -----

    def add_book(self, title, author, copies):
        new_book = {
            "id": self.gen_id(),
            "title": title,
            "author": author,
            "total_copies": copies,
            "available_copies": copies,
            "added_on": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        Library.data["books"].append(new_book)
        Library.save()

    # ----- Member -----

    def add_member(self, name, email):
        member = {
            "id": self.gen_id("M"),
            "name": name,
            "email": email,
            "borrowed": []
        }
        Library.data["members"].append(member)
        Library.save()

    # ----- Borrow -----

    def borrow(self, member_id, book_id):
        member = None
        book = None

        for m in Library.data["members"]:
            if m["id"] == member_id:
                member = m
                break

        for b in Library.data["books"]:
            if b["id"] == book_id:
                book = b
                break

        if member is None:
            return False, "Member not found."

        if book is None:
            return False, "Book not found."

        if book["available_copies"] == 0:
            return False, "No copies left."

        member["borrowed"].append({
            "book_id": book["id"],
            "title": book["title"],
            "borrow_on": datetime.now().strftime("%Y-%m-%d %H:%M")
        })

        book["available_copies"] -= 1
        Library.save()
        return True, "Borrowed."

    # ----- Return -----

    def return_book(self, member_id, index):
        target = None
        for m in Library.data["members"]:
            if m["id"] == member_id:
                target = m
                break

        if not target:
            return False, "Member not found."

        if index >= len(target["borrowed"]):
            return False, "Invalid selection."

        book_info = target["borrowed"].pop(index)

        for b in Library.data["books"]:
            if b["id"] == book_info["book_id"]:
                b["available_copies"] += 1
                break

        Library.save()
        return True, "Returned."


# ---------------- Streamlit UI -----------------

lib = Library()

st.title("Library Management")

menu = [
    "Add Book",
    "List Books",
    "Add Member",
    "List Members",
    "Borrow",
    "Return"
]

choice = st.sidebar.selectbox("Menu", menu)


# ----- Add Book -----

if choice == "Add Book":
    st.header("Add Book")

    t = st.text_input("Book Title")
    a = st.text_input("Author")
    c = st.number_input("Copies", 1, 50)

    if st.button("Save"):
        if t and a:
            lib.add_book(t, a, c)
            st.success("Book added")
        else:
            st.error("Fill all fields")


# ----- List Books -----

elif choice == "List Books":
    st.header("Books")

    if not Library.data["books"]:
        st.info("No books.")
    else:
        for b in Library.data["books"]:
            st.write(f"**{b['title']}** ({b['id']})")
            st.write("Author:", b["author"])
            st.write("Available:", b["available_copies"])
            st.write("---")


# ----- Add Member -----

elif choice == "Add Member":
    st.header("Add Member")

    n = st.text_input("Name")
    e = st.text_input("Email")

    if st.button("Save"):
        if n and e:
            lib.add_member(n, e)
            st.success("Member added")
        else:
            st.error("Missing info")


# ----- List Members -----

elif choice == "List Members":
    st.header("Members")

    if not Library.data["members"]:
        st.info("No members found.")
    else:
        for m in Library.data["members"]:
            st.write(f"{m['name']} ({m['id']})")
            st.write("Email:", m["email"])
            st.write("Borrowed:", len(m["borrowed"]))
            st.write("---")


# ----- Borrow -----

elif choice == "Borrow":
    st.header("Borrow Book")

    members = {m["id"]: m["name"] for m in Library.data["members"]}
    books = {b["id"]: b["title"] for b in Library.data["books"] if b["available_copies"] > 0}

    if not members:
        st.warning("No members.")
    elif not books:
        st.warning("No books left.")
    else:
        mid = st.selectbox("Member", list(members.keys()))
        bid = st.selectbox("Book", list(books.keys()))

        if st.button("Borrow"):
            ok, msg = lib.borrow(mid, bid)
            st.success(msg) if ok else st.error(msg)


# ----- Return -----

elif choice == "Return":
    st.header("Return Book")

    members = {m["id"]: m for m in Library.data["members"]}

    if not members:
        st.warning("No members.")
    else:
        mid = st.selectbox("Member", list(members.keys()))
        m = members[mid]

        if not m["borrowed"]:
            st.info("No borrowed books.")
        else:
            opts = [f"{b['title']} ({b['book_id']})" for b in m["borrowed"]]
            idx = st.selectbox("Select Book", range(len(opts)), format_func=lambda i: opts[i])

            if st.button("Return"):
                ok, msg = lib.return_book(mid, idx)
                st.success(msg) if ok else st.error(msg)
