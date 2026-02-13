'''from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),  # Root URL
    path('UserLogin/', views.UserLogin, name="UserLogin"),  # Login page
    #path('UserLoginAction/', views.UserLoginAction, name="UserLoginAction"),  # Login processing
    path('UploadFile/', views.upload_file, name="UploadFile"),  # File Upload
    path('UploadFileAction/', views.upload_file_action, name='UploadFileAction'),  # File processing
    path('Aboutus/', views.Aboutus, name="Aboutus"),  # About Us page
    path('LoadDataset/', views.load_dataset, name="LoadDataset"),  # Dataset Loader
    path('TrainCNN/', views.train_cnn, name="TrainCNN"),  # Train CNN Model
    path('register/', views.UserRegister, name='userregister'),  # User Registration
    path('generate-pdf/', views.generate_pdf_report, name='generate_pdf'),  # PDF Generator
    path('login/', views.UserLogin, name="login"),  # Login (consistent name)
    #path('user/login/', views.UserLogin, name='UserLogin'),
    path('user/login/', views.UserLogin, name='user_login'),
    path('upload/', views.upload_file, name='upload_file'),
    # path('user/login/', views.UserLoginAction, name='UserLoginAction'),
    #path('upload/', views.upload_file_view, name='UploadFile'),  

]'''
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('login/', views.UserLogin, name="UserLogin"),
    path('upload/', views.upload_file, name='UploadFile'),
    path('upload/action/', views.upload_file_action, name='UploadFileAction'),
    path('about/', views.Aboutus, name="Aboutus"),
    path('register/', views.UserRegister, name='userregister'),
    path('generate-pdf/', views.generate_pdf_report, name='generate_pdf'),
    path('load-dataset/', views.load_dataset, name="LoadDataset"),
    path('train-cnn/', views.train_cnn, name="TrainCNN"),
    path('feedback/', views.feedback_view, name='feedback'),
]

