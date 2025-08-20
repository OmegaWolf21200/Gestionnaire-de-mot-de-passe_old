import sqlite3 as sql
from tkinter import *
from tkinter import messagebox
import pyperclip
import string
import random
import time
import hashlib


conn = sql.connect("data_password.db")
activeusername = ""


def logsignin():
    req = f"SELECT * FROM Users WHERE Username = '{username.get()}'"
    cur = conn.cursor()
    result = cur.execute(req)
    global activeusername
    keys.delete(0, END)
    activeusername = ""
    add.config(fg="red")
    addgen.config(fg="red")
    get.config(fg="red")
    delete.config(fg="red")

    try:
        listeofatt = list(result)[0]
        hash = hashlib.sha256()
        hash.update(bytes(password.get(),"utf-8"))

        if listeofatt[2] == hash.hexdigest():
            activeusername = username.get()
            username.config(fg="black")
            password.config(fg="black")
            add.config(fg="black")
            addgen.config(fg="black")
            get.config(fg="black")
            delete.config(fg="black")

            reqgetpass = f"SELECT * FROM {activeusername}"
            cur2 = conn.cursor()
            passw = cur2.execute(reqgetpass)
            total = list(passw)
            t = 0
            for i in total:
                keys.insert(t, i[0])
                t += 1

        else:
            messagebox.showwarning("ERROR", "Le mot de passe rentré est incorrect")
            username.config(fg="#cc9c00")
            password.config(fg="#cc9c00")



    except IndexError:
        if username.get() != "" or password.get() != "":
            response = messagebox.askyesno("ERROR", "Le compte n'a pas pu être trouvé.\nVoullez vous en crée un nouveau ?")
            if response:
                req2 = f"CREATE TABLE IF NOT EXISTS {username.get()}(Key TEXT PRIMARY KEY NOT NULL UNIQUE,Password NOT NULL)"
                cur2 = conn.cursor()
                cur2.execute(req2)
                conn.commit()

                passhash = hashlib.sha256()
                passhash.update(bytes(password.get(), "utf-8"))

                req3 = f"INSERT INTO Users (Username, Masterpassword) VALUES ('{username.get()}','{passhash.hexdigest()}')"
                cur3 = conn.cursor()
                cur3.execute(req3)
                conn.commit()

                username.config(fg="black")
                password.config(fg="black")
                add.config(fg="black")
                addgen.config(fg="black")
                get.config(fg="black")
                delete.config(fg="black")

                activeusername = username.get()
                messagebox.showinfo("Compte","Le compte à bien été crée")


            else:
                username.config(fg="red")
                password.config(fg="red")
        else:
            messagebox.showwarning("Compte","Un champs n'a pas été remplie")


def adds():
    if activeusername != "":
        app_add = Toplevel()
        app_add.title("ADD")
        app_add.geometry("210x80")

        tkey = Label(app_add, text="Clé:")
        tkey.grid(row=0, column=0)
        key = Entry(app_add)
        key.grid(row=0, column=1, pady=2)

        tpass = Label(app_add, text="Mot de passe:")
        tpass.grid(row=1, column=0)
        passw = Entry(app_add)
        passw.grid(row=1, column=1, pady=2)

        def actionadd():
            req = f"INSERT INTO {activeusername} VALUES ('{key.get()}', '{passw.get()}')"
            cur = conn.cursor()
            cur.execute(req)
            conn.commit()

            keys.insert(END, key.get())

            app_add.destroy()

        confirm = Button(app_add, text="Confirmer", command=actionadd)
        confirm.grid(row=2, column=0, columnspan=2)
    else:
        messagebox.showwarning("Problème de compte", "Vous ne vous êtes pas connecter")


def addgens():
    if activeusername != "":
        app_gen = Toplevel()
        app_gen.title("Mot de passe générer")
        app_gen.geometry("260x105")
        f = Frame(app_gen)

        tkey = Label(f, text="Clé:")
        tkey.grid(row=0, column=0)

        key = Entry(f)
        key.grid(row=0, column=1)

        tnum = Label(f, text="Nombre de caractère:")
        nume = Entry(f)

        tnum.grid(row=1, column=0)
        nume.grid(row=1, column=1)

        c = Frame(app_gen)

        IsMin = BooleanVar()
        IsMaj = BooleanVar()
        IsNum = BooleanVar()
        IsSpe = BooleanVar()

        tchoice = Label(c, text="Option:")
        tchoice.grid(row=0, column=0)

        min = Checkbutton(c, text="az", variable=IsMin)
        maj = Checkbutton(c, text="AZ", variable=IsMaj)
        num = Checkbutton(c, text="19", variable=IsNum)
        spe = Checkbutton(c, text="@#", variable=IsSpe)

        min.grid(row=0, column=1)
        maj.grid(row=0, column=2)
        num.grid(row=0, column=3)
        spe.grid(row=0, column=4)

        def generate_password():
            select = []

            if IsMin.get():
                select += (string.ascii_lowercase)
            if IsMaj.get():
                select += (string.ascii_uppercase)
            if IsNum.get():
                select += (string.digits)
            if IsSpe.get():
                select += (string.punctuation)

            if not IsMin and not IsMaj and not IsNum and not IsSpe:
                select.append(string.ascii_lowercase)

            random.shuffle(select)
            random.shuffle(select)
            random.shuffle(select)

            confirmed = False
            while not confirmed:
                gpassword = ""
                for i in range(int(nume.get())):
                    gpassword += select[random.randint(0, len(select))]

                r = messagebox.askquestion("Mot de passe généré", f"Ce mot de passe vous convient : {gpassword} ?")
                time.sleep(0.5)
                if r == "yes":
                    confirmed = True

            req = f"INSERT INTO {activeusername} VALUES ('{key.get()}','{gpassword}')"
            cur = conn.cursor()
            cur.execute(req)
            conn.commit()

            keys.insert(END, key.get())
            app_gen.destroy()

        confirm = Button(app_gen, text="Confirmer", command=generate_password)

        f.pack(pady=5)
        c.pack()
        confirm.pack()

        app_gen.mainloop()

    else:
        messagebox.showwarning("Problème de compte", "Vous ne vous êtes pas connecter")


def gets():
    if activeusername != "":
        selection = keys.selection_get()
        req = f"SELECT * FROM {activeusername} WHERE Key = '{selection}'"
        cur = conn.cursor()
        result = cur.execute(req)
        resultat = list(result)
        messagebox.showinfo("Mot de passe",
                            f"Le mot de passe est : {resultat[0][1]}\nIl a été collé dans le presse papier")
        pyperclip.copy(resultat[0][1])
    else:
        messagebox.showwarning("Problème de compte", "Vous ne vous êtes pas connecter")


def deletes():
    if activeusername != "":
        selection = keys.selection_get()
        req = f"DELETE FROM {activeusername} WHERE Key = '{selection}'"
        cur = conn.cursor()
        cur.execute(req)
        conn.commit()

        keys.delete(0, END)
        reqgetpass = f"SELECT * FROM {activeusername}"
        cur2 = conn.cursor()
        passw = cur2.execute(reqgetpass)
        total = list(passw)
        t = 0
        for i in total:
            keys.insert(t, i[0])
            t += 1

        messagebox.showinfo("Suppresion", "Le mot de passe à bien été supprimé")
    else:
        messagebox.showwarning("Problème de compte", "Vous ne vous êtes pas connecter")


app = Tk()
app.title("Dashpy")
app.geometry("400x470")
app.minsize(400,470)
app.maxsize(400,500)

fsup = Frame(app)
fcon = Frame(app, bg="#dbdbdb")
fbutton = Frame()

luser = Label(fcon, text="Username:", bg="#dbdbdb")
luser.grid(row=0, column=0, padx=2)

username = Entry(fcon)
username.grid(row=0, column=1, padx=2)

lpass = Label(fcon, text="Password:", bg="#dbdbdb")
lpass.grid(row=0, column=2, padx=2)

password = Entry(fcon, show=".")
password.grid(row=0, column=3, padx=2)

connexion = Button(fcon, text="Connexion/Inscription", command=logsignin)
connexion.grid(row=1, column=0, columnspan=4, pady=5)

fcon.pack(side="top", fill="x", expand=YES)

keys = Listbox(app, height=25, width=30)
keys.pack(side="left", fill="y", pady=5)

fbutton.config(bg="#696969")

add = Button(fbutton, text="ADD", width=10, command=adds, fg="red")
add.grid(row=0, column=0, pady=5, padx=5)

addgen = Button(fbutton, text="ADD GEN", width=10, fg="red", command=addgens)
addgen.grid(row=1, column=0, pady=5, padx=5)

get = Button(fbutton, text="GET", width=10, command=gets, fg="red")
get.grid(row=2, column=0, pady=5, padx=5)

delete = Button(fbutton, text="DEL", width=10, command=deletes, fg="red")
delete.grid(row=3, column=0, pady=5, padx=5)

fbutton.pack(side="left", padx=10)

app.mainloop()
