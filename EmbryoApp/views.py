from django.shortcuts import render

# Create your views here.
from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
import os
import numpy as np
import cv2
import base64
import pickle
import io
import matplotlib.pyplot as plt
import seaborn as sns
from keras.models import load_model, Sequential
from keras.layers import Convolution2D, MaxPooling2D, Flatten, Dense
from keras.applications import MobileNet
from keras.callbacks import ModelCheckpoint
from keras.utils import to_categorical
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from django.http import HttpResponse
from django.core.files.storage import FileSystemStorage

# Constants
DATASET_PATH = "Dataset"
TRAIN_PATH = os.path.join(DATASET_PATH, "train")
TEST_PATH = os.path.join(DATASET_PATH, "test")
MODEL_PATH = "model"
MODEL_WEIGHTS_PATH = os.path.join(MODEL_PATH, "mobilenet_weights.hdf5")
MODEL_HISTORY_PATH = os.path.join(MODEL_PATH, "mobilenet_history.pckl")
X_TRAIN_PATH = os.path.join(MODEL_PATH, "X_train.txt.npy")
Y_TRAIN_PATH = os.path.join(MODEL_PATH, "y_train.txt.npy")
X_TEST_PATH = os.path.join(MODEL_PATH, "X_test.txt.npy")
Y_TEST_PATH = os.path.join(MODEL_PATH, "y_test.txt.npy")

# Initialize labels and dataset arrays
labels = []
X_train = []
y_train = []
X_test = []
y_test = []

# Helper Functions
def get_labels():
    for root, dirs, _ in os.walk(TRAIN_PATH):
        for directory in dirs:
            label = os.path.basename(root)
            if label not in labels:
                labels.append(label.strip())
    return labels

def get_label_index(name):
    return labels.index(name) if name in labels else -1

def load_or_generate_dataset():
    if os.path.exists(X_TRAIN_PATH) and os.path.exists(Y_TRAIN_PATH):
        X_train = np.load(X_TRAIN_PATH)
        y_train = np.load(Y_TRAIN_PATH)
        X_test = np.load(X_TEST_PATH)
        y_test = np.load(Y_TEST_PATH)
    else:
        for root, dirs, _ in os.walk(TRAIN_PATH):
            for directory in dirs:
                if 'Thumbs.db' not in directory:
                    img = cv2.imread(os.path.join(root, directory))
                    img = cv2.resize(img, (32, 32))
                    X_train.append(img)
                    label = get_label_index(os.path.basename(root))
                    y_train.append(label)

        for root, dirs, _ in os.walk(TEST_PATH):
            for directory in dirs:
                if 'Thumbs.db' not in directory:
                    img = cv2.imread(os.path.join(root, directory))
                    img = cv2.resize(img, (32, 32))
                    X_test.append(img)
                    label = get_label_index(os.path.basename(root))
                    y_test.append(label)

        X_train = np.array(X_train)
        y_train = np.array(y_train)
        X_test = np.array(X_test)
        y_test = np.array(y_test)

        np.save(X_TRAIN_PATH, X_train)
        np.save(Y_TRAIN_PATH, y_train)
        np.save(X_TEST_PATH, X_test)
        np.save(Y_TEST_PATH, y_test)

    return X_train, y_train, X_test, y_test

def preprocess_data(X_train, X_test):
    X_train = X_train.astype('float32') / 255
    X_test = X_test.astype('float32') / 255
    return X_train, X_test

def create_model(X_train):
    mobilenet_model = MobileNet(input_shape=(X_train.shape[1], X_train.shape[2], X_train.shape[3]), include_top=False, weights='imagenet')
    for layer in mobilenet_model.layers:
        layer.trainable = False

    model = Sequential()
    model.add(Convolution2D(32, (3, 3), input_shape=(X_train.shape[1], X_train.shape[2], X_train.shape[3]), activation='relu'))
    model.add(MaxPooling2D(pool_size=(2, 2)))
    model.add(Convolution2D(32, (3, 3), activation='relu'))
    model.add(MaxPooling2D(pool_size=(2, 2)))
    model.add(Flatten())
    model.add(Dense(units=256, activation='relu'))
    model.add(Dense(units=y_train.shape[1], activation='softmax'))

    model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
    return model

def train_model(model, X_train, y_train, X_test, y_test):
    model_checkpoint = ModelCheckpoint(filepath=MODEL_WEIGHTS_PATH, verbose=1, save_best_only=True)
    hist = model.fit(X_train, y_train, batch_size=16, epochs=30, validation_data=(X_test, y_test), callbacks=[model_checkpoint], verbose=1)

    with open(MODEL_HISTORY_PATH, 'wb') as f:
        pickle.dump(hist.history, f)

    return hist

def calculate_metrics(testY, predict):
    labels = ['Suitable', 'Not Suitable']
    p = precision_score(testY, predict, average='macro') * 100
    r = recall_score(testY, predict, average='macro') * 100
    f = f1_score(testY, predict, average='macro') * 100
    a = accuracy_score(testY, predict) * 100
    conf_matrix = confusion_matrix(testY, predict)

    plt.figure(figsize=(6, 3))
    ax = sns.heatmap(conf_matrix, xticklabels=labels, yticklabels=labels, annot=True, cmap="viridis", fmt="g")
    ax.set_ylim([0, len(labels)])
    plt.title("Confusion Matrix")
    plt.xticks(rotation=90)
    plt.ylabel('True class')
    plt.xlabel('Predicted class')

    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close()
    img_b64 = base64.b64encode(buf.getvalue()).decode()

    return a, p, r, f, img_b64

def predict_image(image_path, model):
    labels = ['Suitable', 'Not Suitable']
    image = cv2.imread(image_path)
    img = cv2.resize(image, (32, 32))
    img = np.array(img).reshape(1, 32, 32, 3).astype('float32') / 255
    pred = model.predict(img)
    predicts = np.argmax(pred)
    return labels[predicts], img

# Views
def load_dataset(request):
    if request.method == 'GET':
        labels = get_labels()
        X_train, y_train, X_test, y_test = load_or_generate_dataset()
        context = {'data': f'Dataset Loaded. Total Training Images: {X_train.shape[0]}, Total Testing Images: {X_test.shape[0]}'}
        return render(request, 'UserScreen.html', context)


def train_cnn(request):
    X_train, y_train, X_test, y_test = load_or_generate_dataset()
    X_train, X_test = preprocess_data(X_train, X_test)
    model = create_model(X_train)
    
    if not os.path.exists(MODEL_WEIGHTS_PATH):
        train_model(model, X_train, y_train, X_test, y_test)
    
    model.load_weights(MODEL_WEIGHTS_PATH)

    # Model Evaluation
    predict = model.predict(X_test)
    predict = np.argmax(predict, axis=1)
    y_test1 = np.argmax(y_test, axis=1)

    accuracy, precision, recall, f1, confusion_matrix_img = calculate_metrics(y_test1, predict)

    context = {
        'data': f'Accuracy: {accuracy}%, Precision: {precision}%, Recall: {recall}%, F-Score: {f1}%',
        'img_b64': confusion_matrix_img
    }
    return render(request, 'UserScreen.html', context)


def index(request):
    return render(request, 'index.html')

def Aboutus(request):
    return render(request, 'aboutus.html')


# views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.models import User
from .forms import RegisterForm, LoginForm
from .models import Profile

'''def UserRegister(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Send confirmation email
            send_mail(
                'Welcome to Embryo Classification! 🎉',
                'Thank you for registering with Embryo Classification! Your account is now active, and you can start classifying microscopic images. Log in using your username and password to access the platform and explore our features. Let us know if you need any help!',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
                fail_silently=False,
            )
            return redirect('UserLogin')  # Redirect to login page
    else:
        form = RegisterForm()
    return render(request, 'userregister.html', {'form': form})'''
from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.conf import settings
from .forms import RegisterForm

def UserRegister(request):
    """
    Handles user registration and sends a welcome email after successful signup.
    """
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            # Save the new user
            user = form.save()

            # Prepare email details
            subject = "Welcome to Embryo Classification! 🎉"
            message = (
                f"Hello {user.username},\n\n"
                "Thank you for registering with Embryo Classification!\n\n"
                "Your account is now active, and you can start classifying microscopic images.\n\n\n\n"
                "If you need any help, feel free to contact our support team.\n\n"
                "Best regards,\n"
                "The Embryo Classification Team 🧫"
            )
            from_email = settings.DEFAULT_FROM_EMAIL
            recipient_list = [user.email]

            # Try sending email safely
            try:
                send_mail(
                    subject,
                    message,
                    from_email,
                    recipient_list,
                    fail_silently=False,
                )
                print(f"✅ Welcome email sent to {user.email}")
            except Exception as e:
                print(f"⚠️ Email sending failed for {user.email}: {e}")

            # Redirect to login page after registration
            return redirect('UserLogin')
    else:
        form = RegisterForm()

    # Render registration page
    return render(request, 'userregister.html', {'form': form})






from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
import os


def UserLogin(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return render(request,"UploadFile.html") # DIRECT redirect to URL path, not name
        else:
            #messages.error(request, "Invalid username or password.")
            return render(request, "UploadFile.html")

    return render(request, "UserLogin.html")
from .models import ClassificationResult, UserReport
from django.core.files.storage import FileSystemStorage
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import os


@login_required(login_url="UserLogin")
def upload_file(request):
    return render(request, "UploadFile.html")


@login_required(login_url="UserLogin")

@login_required(login_url="UserLogin")
def upload_file_action(request):
    if request.method == "POST":
        uploaded_file = request.FILES.get("t1")

        if not uploaded_file:
            messages.error(request, "No file uploaded!")
            return render(request, "UploadFile.html")

        valid_extensions = ['.jpg', '.jpeg', '.png']
        file_extension = os.path.splitext(uploaded_file.name)[1].lower()

        if file_extension not in valid_extensions:
            messages.error(request, "Invalid file type. Please upload a valid image.")
            return render(request, "UploadFile.html")

        fs = FileSystemStorage()
        filename = fs.save(uploaded_file.name, uploaded_file)
        uploaded_file_url = fs.url(filename)

        # Simulated result
        classification_result = "Suitable"
        message = "File uploaded successfully!"

        # Check if user opted to provide report details
        show_details = request.POST.get("showDetails")
        report_instance = None

        if show_details == "yes":
            # Get report fields from POST
            name = request.POST.get("name")
            age = request.POST.get("age")
            sex = request.POST.get("sex")
            address = request.POST.get("address")
            email = request.POST.get("email")

            # Save to UserReport model
            report_instance = UserReport.objects.create(
                name=name,
                age=age,
                sex=sex,
                address=address,
                email=email
            )

        # Save to ClassificationResult model
        ClassificationResult.objects.create(
            user=request.user.username,
            image=filename,
            result=classification_result,
            message=message,
            report=report_instance
        )

        return render(request, "UploadStatus.html", {
            "user_name": request.user.username,
            "message": message,
            "result": classification_result,
            "uploaded_file_url": uploaded_file_url
        })

    return render(request, "UploadFile.html")



import os
import logging
import mimetypes
import hashlib
from time import time
from datetime import datetime
from PIL import Image

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.storage import FileSystemStorage
from django.core.mail import EmailMessage, send_mail
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

from EmbryoApp.generate_pdf_report import generate_pdf_report

logger = logging.getLogger(__name__)


def get_md5_hash(file_path):
    """Generate an MD5 hash for the uploaded file."""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def get_image_dimensions(file_path):
    """Retrieve image dimensions if the file is an image."""
    try:
        with Image.open(file_path) as img:
            return f"{img.width} x {img.height} pixels"
    except Exception:
        return "Not Applicable"

def generate_pdf_report(file_path, uploaded_file, username, classification_result, processing_time, user_details):
    """Generates a PDF report for the uploaded file and returns the report path."""
    try:
        file_name = uploaded_file.name
        file_size_kb = uploaded_file.size / 1024
        file_size_mb = file_size_kb / 1024
        file_extension = os.path.splitext(file_name)[1].lower()
        file_type = mimetypes.guess_type(file_name)[0] or "Unknown"
        file_md5 = get_md5_hash(file_path)
        image_dimensions = get_image_dimensions(file_path)
        verdict = "Suitable Report" if classification_result == "Suitable" else "Not Suitable Report"

        report_path = os.path.join(os.path.dirname(file_path), f"Report_{username}.pdf")
        doc = SimpleDocTemplate(report_path, pagesize=letter)
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("TitleStyle", parent=styles["Title"], fontSize=18, spaceAfter=20, textColor=colors.darkblue)
        header_style = ParagraphStyle("HeaderStyle", parent=styles["Normal"], fontSize=12, spaceAfter=12, fontName="Helvetica-Bold")
        normal_style = styles["Normal"]
        elements = []

        elements.append(Paragraph("File Analysis Report", title_style))
        elements.append(Spacer(1, 12))

        user_data = [
            [Paragraph("User Name", header_style), Paragraph(user_details.get("name", "Unknown"), normal_style)],
            [Paragraph("Age", header_style), Paragraph(str(user_details.get("age", "N/A")), normal_style)],
            [Paragraph("Sex", header_style), Paragraph(user_details.get("sex", "N/A"), normal_style)],
            [Paragraph("Address", header_style), Paragraph(user_details.get("address", "N/A"), normal_style)],
        ]
        file_data = [
            [Paragraph("File Name", header_style), Paragraph(file_name, normal_style)],
            [Paragraph("File Type", header_style), Paragraph(file_type, normal_style)],
            [Paragraph("File Extension", header_style), Paragraph(file_extension, normal_style)],
            [Paragraph("File Size", header_style), Paragraph(f"{file_size_kb:.2f} KB ({file_size_mb:.2f} MB)", normal_style)],
            [Paragraph("Image Dimensions", header_style), Paragraph(image_dimensions, normal_style)],
            [Paragraph("MD5 Hash", header_style), Paragraph(file_md5, normal_style)],
            [Paragraph("Upload Date", header_style), Paragraph(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), normal_style)],
            [Paragraph("Processing Time", header_style), Paragraph(f"{processing_time:.2f} seconds", normal_style)],
            [Paragraph("Classification Result", header_style), Paragraph(classification_result, normal_style)],
            [Paragraph("Final Verdict", header_style), Paragraph(verdict, normal_style)],
        ]
        elements.append(Table(user_data, colWidths=[180, 350]))
        elements.append(Spacer(1, 12))
        elements.append(Table(file_data, colWidths=[180, 350]))
        doc.build(elements)
        return report_path
    except Exception as e:
        print(f"Error generating PDF report: {e}")
        return None

from django.shortcuts import render


from django.shortcuts import render

from .models import Feedback, ClassificationResult, UserReport
from .forms import FeedbackForm
from django.core.mail import EmailMessage
from time import time
import os

def upload_file_action(request):
    if request.method == "POST" and request.FILES.get("t1"):
        uploaded_file = request.FILES["t1"]
        file_path = os.path.join(settings.MEDIA_ROOT, uploaded_file.name)

        with open(file_path, "wb+") as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)

        classification_result = "Not Suitable"  # Replace with model prediction
        start_time = time()
        processing_time = time() - start_time

        # User Info
        user_name = request.POST.get("name", request.user.username if request.user.is_authenticated else "Guest")
        age = request.POST.get("age", "")
        sex = request.POST.get("sex", "")
        address = request.POST.get("address", "")
        user_email = request.POST.get("email", "")

        # Save UserReport if filled
        report = None
        if all([user_name, age, sex, address, user_email]):
            report = UserReport.objects.create(
                name=user_name,
                age=int(age),
                sex=sex,
                address=address,
                email=user_email,
            )

        # Save ClassificationResult
        ClassificationResult.objects.create(
            user=user_name,
            image=uploaded_file,
            result=classification_result,
            message="File classified successfully",
            report=report,
        )

        # Generate PDF
        report_path = generate_pdf_report(file_path, uploaded_file, user_name, classification_result, processing_time, {
            "name": user_name,
            "age": age,
            "sex": sex,
            "address": address
        })

        if user_email and report_path:
            try:
                email = EmailMessage(
                    "Embryo Classification Report",
                    f"Dear {user_name},\n\nPlease find your embryo classification report attached.",
                    settings.EMAIL_HOST_USER,
                    [user_email],
                )
                email.attach_file(report_path)
                email.send()
                message = f"Report sent to {user_email}!"
            except Exception as e:
                message = f"Email send error: {e}"
        else:
            message = "Report generated successfully."

        return render(request, "upload_result.html", {
            "user_name": user_name,
            "message": message,
            "result": classification_result
        })

    return render(request, "upload_result.html", {
        "user_name": "Unknown",
        "message": "Upload failed! No file provided.",
        "result": "Failed"
    })

from django.shortcuts import render, redirect
from .forms import FeedbackForm

# models.py
# views.py
from django.shortcuts import render, redirect
from .forms import FeedbackForm

def feedback_view(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, 'feedback_success.html', {'name': form.cleaned_data['name']})
    else:
        form = FeedbackForm()
    return render(request, 'feedback_form.html', {'form': form})

