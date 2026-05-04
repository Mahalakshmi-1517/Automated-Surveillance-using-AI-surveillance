from flask import Flask, render_template, request, session, flash

import mysql.connector
import base64, os, sys

app = Flask(__name__)
app.config['SECRET_KEY'] = 'aaa'


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/AdminLogin')
def AdminLogin():
    return render_template('AdminLogin.html')


@app.route('/NewUser')
def NewUser():
    import LiveRecognition  as liv
    liv.att()
    del sys.modules["LiveRecognition"]
    return render_template('NewUser.html')


@app.route("/adminlogin", methods=['GET', 'POST'])
def adminlogin():
    error = None
    if request.method == 'POST':
        if request.form['uname'] == 'admin' and request.form['password'] == 'admin':

            conn = mysql.connector.connect(user='root', password='', host='localhost', database='3smartcrimenalpy')
            cur = conn.cursor()
            cur.execute("SELECT * FROM regtb ")
            data = cur.fetchall()
            flash("you are successfully Login")
            return render_template('AdminHome.html', data=data)

        else:
            flash("UserName or Password Incorrect!")
            return render_template('AdminLogin.html')


@app.route("/EntryInfo")
def EntryInfo():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='3smartcrimenalpy')
    cur = conn.cursor()
    cur.execute("SELECT * FROM entrytb  ")
    data = cur.fetchall()
    return render_template('EntryInfo.html', data=data)


@app.route("/AdminHome")
def AdminHome():
    conn = mysql.connector.connect(user='root', password='', host='localhost', database='3smartcrimenalpy')
    cur = conn.cursor()
    cur.execute("SELECT * FROM regtb  ")
    data = cur.fetchall()
    return render_template('AdminHome.html', data=data)

@app.route("/Remove")
def Remove():
    id = request.args.get('lid')

    conn = mysql.connector.connect(user='root', password='', host='localhost', database='3smartcrimenalpy')
    cursor = conn.cursor()
    cursor.execute("Delete  from  regtb  where id='" + id + "' ")
    conn.commit()
    conn.close()

    conn = mysql.connector.connect(user='root', password='', host='localhost', database='3smartcrimenalpy')
    cur = conn.cursor()
    cur.execute("SELECT * FROM regtb  ")
    data = cur.fetchall()
    return render_template('AdminHome.html', data=data)


@app.route("/newuser", methods=['GET', 'POST'])
def newuser():
    if request.method == 'POST':
        name = request.form['name']
        mobile = request.form['mobile']

        address = request.form['address']
        username = request.form['uname']
        cinfo = request.form['cinfo']
        cid = request.form['cid']

        outFileName = 'static/user/' + username + '.jpg'

        conn = mysql.connector.connect(user='root', password='', host='localhost', database='3smartcrimenalpy')
        cursor = conn.cursor()
        cursor.execute(
            "insert into regtb values('','" + name + "','" + mobile + "','" + address + "','" + username + "','"+ cid +"','"+
          cinfo  +"','"+ outFileName +"')")
        conn.commit()
        conn.close()
        flash("Record Saved!")

    return render_template('NewUser.html')

@app.route("/Verify")
def Verify():
    import LiveRecognition2  as liv
    # liv.att()
    del sys.modules["LiveRecognition2"]

    conn = mysql.connector.connect(user='root', password='', host='localhost', database='3smartcrimenalpy')
    cur = conn.cursor()
    cur.execute("select *from entrytb ORDER BY id DESC LIMIT 1 ")
    data = cur.fetchall()
    return render_template('Userentryinfo.html', data=data)



@app.route("/DangerousAction")
def DangerousAction():
    import cv2
    from ultralytics import YOLO

    # Load the YOLOv8 model

    # Open the video file
    # video_path = "path/to/your/video/file.mp4"
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        flash("Could not open camera.",'error')
        return render_template('index.html')

    dd1 = 0
    model = YOLO('runs/detect/weapon/weights/best.pt')
    # Loop through the video frames
    while cap.isOpened():
        # Read a frame from the video
        success, frame = cap.read()

        if success:
            # Run YOLOv8 inference on the frame
            results = model(frame, conf=0.4)
            for result in results:
                if result.boxes:
                    box = result.boxes[0]
                    class_id = int(box.cls)
                    object_name = model.names[class_id]
                    print(object_name)

                    if object_name != 'person':
                        dd1 += 1

                    if dd1 == 20:
                        dd1 = 0
                        import winsound

                        filename = 'alert.wav'
                        winsound.PlaySound(filename, winsound.SND_FILENAME)

                        annotated_frame = results[0].plot()

                        cv2.imwrite("alert.jpg", annotated_frame)
                        sendmail()
                        sendmsg("9486365535", "Prediction Name:" + object_name)

                        cap.release()
                        cv2.destroyAllWindows()


                        import LiveRecognition2 as liv
                        # liv.att()
                        del sys.modules["LiveRecognition2"]

                        conn = mysql.connector.connect(user='root', password='', host='localhost',
                                                       database='3smartcrimenalpy')
                        cur = conn.cursor()
                        cur.execute("select *from entrytb ORDER BY id DESC LIMIT 1 ")
                        data = cur.fetchall()
                        return render_template('Userentryinfo.html', data=data)



            # Visualize the results on the frame
            annotated_frame = results[0].plot()

            # Display the annotated frame
            cv2.imshow("YOLOv8 Inference", annotated_frame)

            # Break the loop if 'q' is pressed
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    # Release the video capture object and close the display window
    cap.release()
    cv2.destroyAllWindows()


def sendmsg(targetno, message):
    import requests
    requests.post(
        "http://sms.creativepoint.in/api/push.json?apikey=6555c521622c1&route=transsms&sender=FSSMSS&mobileno=" + targetno + "&text=Dear customer your msg is " + message + "  Sent By FSMSG FSSMSS")


def sendmail():
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    from email.mime.base import MIMEBase
    from email import encoders

    fromaddr = "projectmailm@gmail.com"
    toaddr = "sangeeth5535@gmail.com"

    # instance of MIMEMultipart
    msg = MIMEMultipart()

    # storing the senders email address
    msg['From'] = fromaddr

    # storing the receivers email address
    msg['To'] = toaddr

    # storing the subject
    msg['Subject'] = "Alert"

    # string to store the body of the mail
    body = "Dangerous Action Detection"

    # attach the body with the msg instance
    msg.attach(MIMEText(body, 'plain'))

    # open the file to be sent
    filename = "alert.jpg"
    attachment = open("alert.jpg", "rb")

    # instance of MIMEBase and named as p
    p = MIMEBase('application', 'octet-stream')

    # To change the payload into encoded form
    p.set_payload((attachment).read())

    # encode into base64
    encoders.encode_base64(p)

    p.add_header('Content-Disposition', "attachment; filename= %s" % filename)

    # attach the instance 'p' to instance 'msg'
    msg.attach(p)

    # creates SMTP session
    s = smtplib.SMTP('smtp.gmail.com', 587)

    # start TLS for security
    s.starttls()

    # Authentication
    s.login(fromaddr,"tdyr kebi hnyr yzyh")

    # Converts the Multipart msg into a string
    text = msg.as_string()

    # sending the mail
    s.sendmail(fromaddr, toaddr, text)

    # terminating the session
    s.quit()

if __name__ == '__main__':
    app.run(debug=True, use_reloader=True)
