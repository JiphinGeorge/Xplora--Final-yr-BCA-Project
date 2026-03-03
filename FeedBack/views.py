from django.shortcuts import render,redirect
from django.http import HttpResponse

from .models import userdetails
from .forms import UserForm
from django.contrib import messages
def index(request):
    return render(request,'index.html')

def reg_view(request):
    if request.method=="POST":
        form=UserForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
        else :
            print(form.errors)
    else:
        form=UserForm()
    return render(request,'registration.html',{"form":form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        try:
            user = userdetails.objects.get(username=username)
            if user.password == password:
                request.session['user_id'] = user.id
                messages.success(request,f"welcome, {username}!")
                return redirect('userdashboard')
            else:
                messages.error(request,"Incorrect Password.")
        except userdetails.DoesNotExist:
            messages.error(request,"Username Does Not Exist.")
            
    return render(request,'login.html')


from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages

def admins_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        if username == "myadmin" and password == "mypassword":
            return redirect('admindashboard')  # Redirect after successful login

        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return redirect('dashboard')  
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'adminlogin.html')

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

def admin_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:  # Allow only admin users
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'admin_login.html')

def admindashboard_view(request):
    return render(request, 'admin_dashboard.html')

def manageusers_view(request):
    users = userdetails.objects.all()  # Fetch all users
    return render(request, 'manage_users.html', {'users': users})



def delete_user(request, user_id):
    try:
        user = userdetails.objects.get(id=user_id)  # Get user by ID
        user.delete() 
        messages.success(request, "User deleted successfully.")  # Show success message
    except userdetails.DoesNotExist:
        messages.error(request, "User not found.")  # Show error message if user doesn't exist
    return redirect('manageusers') 

# chatbot/views.py

from django.shortcuts import render
from django.http import JsonResponse
import random
import nltk
import pickle
import os
import csv
from nltk.stem.wordnet import WordNetLemmatizer
from nltk.tokenize import RegexpTokenizer
from nltk import pos_tag

# Load NLTK resources
nltk.download('stopwords')
nltk.download('punkt')
nltk.download('wordnet')
nltk.download('averaged_perceptron_tagger_eng')

# Preprocessing functions
def preprocess(sentence):
    sentence = sentence.lower()
    tokenizer = RegexpTokenizer(r'\w+')
    tokens = tokenizer.tokenize(sentence)
    tagged_tokens = pos_tag(tokens)
    # Exclude proper nouns from filtering
    filtered_words = [word for word, tag in tagged_tokens if tag not in ['NNP', 'NNPS']]
    return filtered_words

def extract_features(text):
    words = preprocess(text)
    return [WordNetLemmatizer().lemmatize(word) for word in words]

# Chatbot functions
tour = ['Munnar', 'Alleppey', 'Kochi', 'Wayanad', 'Varkala', 'Kumarakom',
        'Vagamon', 'Kovalam', 'Periyar National Park', 'Poovar', 'Kollam',
        'Idukki', 'Sabarimala', 'Kozhikode', 'Bekal', 'Thrissur',
        'Palakkad', 'Thalassery', 'Trivandrum', 'Nelliyampathy', 'Vythiri',
        'Nilambur', 'Ponmudi', 'Kalpetta', 'Malampuzha', 'Kannur',
        'Kasaragod', 'Kottayam', 'Thekkady']

def reply(input_sentence, classifier):
    category = classifier.classify({word: True for word in extract_features(input_sentence)})
    response = answers.get(category, "I'm sorry, I don't understand that.")
    if category == 'best-places':
        places = answers[category].split(',')
        return ', '.join(random.sample(places, 5))
    for place in tour:
        if category == f'{place}-package':
            items = answers[category].split("', '")
            selected_items = random.sample(items, min(4, len(items)))
            return ', '.join(selected_items)
    for place in tour:
        if category == f'{place}-restaurant':
            items = answers[category].split("', '")
            selected_items = random.sample(items, min(4, len(items)))
            return ', '.join(selected_items)
    for place in tour:
        if category == f'{place}-Hotels':
            items = answers[category].split("', '")
            itemss = []
            for i in items:
                rate = i.split('- rating ')
                rate[1] = rate[1].replace("'", "")
                num = float(rate[1])
                if num >= 8.5 and 'rating' in input_sentence:
                    rate[0] = rate[0].replace('onwards', '')
                    itemss.append(rate[0])
                else:
                    rate[0] = rate[0].replace('onwards', '')
                    itemss.append(rate[0])
            selected_items = random.sample(itemss, min(4, len(itemss)))
            return ', '.join(selected_items)
    return answers[category]

# Load or preprocess data
def get_content(filename):
    with open(filename, 'r') as content_file:
        lines = csv.reader(content_file, delimiter='|')
        return [x for x in lines if len(x) == 3]

if os.path.exists('preprocessed_data.pkl'):
    with open('preprocessed_data.pkl', 'rb') as f:
        data = pickle.load(f)
        answers = data['answers']
        features_data = data['features_data']
else:
    data = get_content('data.txt')
    answers = {}
    features_data = []
    for text, category, answer in data:
        features = extract_features(text)
        features_data.append(({word: True for word in features}, category))
        answers[category] = answer
    with open('preprocessed_data.pkl', 'wb') as f:
        pickle.dump({'answers': answers, 'features_data': features_data}, f)

# Load or train classifier
if os.path.exists('decision_tree_classifier.pkl'):
    with open('decision_tree_classifier.pkl', 'rb') as f:
        classifier = pickle.load(f)
else:
    random.shuffle(features_data)
    split_index = int(len(features_data) * 0.8)
    training_data = features_data[:split_index]
    test_data = features_data[split_index:]
    classifier = nltk.classify.DecisionTreeClassifier.train(training_data)
    with open('decision_tree_classifier.pkl', 'wb') as f:
        pickle.dump(classifier, f)

def userdashboard_view(request):
    if 'user_id' not in request.session:
        messages.error(request, "Please login first to access the dashboard.")
        return redirect('login')
    return render(request, 'userdashboard.html')

# views.py (in your app)

from django.http import JsonResponse
import random
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def get_response(request):
    if request.method == 'POST':
        user_input = request.POST.get('user_input')
        print(f"User input: {user_input}")  # Debugging
        response = reply(user_input, classifier)
        response = response.replace('->', '-').replace("'", '').replace("â", '₹').replace("₹‚¹", '₹').replace("# x20b9;", '₹')
        response = response.split(', ')
        random.shuffle(response)
        response = response[:4]
        return JsonResponse({'response': response})  # Return response as JSON

    return JsonResponse({'error': 'Invalid request method'}, status=400)


# views.py

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import FeedbackForm

def submit_feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save(user=request.user)  # Save the feedback with the logged-in user
    else:
        form = FeedbackForm()

    return render(request, 'submit_feedback.html', {'form': form})


from django.shortcuts import render, redirect
from .models import Feedback
from .forms import FeedbackForm

def add_feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')  # Redirect to feedback listing page
    else:
        form = FeedbackForm()
    return render(request, 'add_feedback.html', {'form': form})



from django.shortcuts import render, get_object_or_404, redirect
from .models import Feedback

def view_feedbacks(request):
    viewed_feedbacks = Feedback.objects.filter(viewed=True)
    not_viewed_feedbacks = Feedback.objects.filter(viewed=False)

    if request.method == 'POST':
        feedback_id = request.POST.get('feedback_id')
        feedback = get_object_or_404(Feedback, id=feedback_id)

        feedback.viewed = True
        feedback.save()

        return redirect('view_feedbacks')

    return render(request, 'view_feedbacks.html', {
        'viewed_feedbacks': viewed_feedbacks,
        'not_viewed_feedbacks': not_viewed_feedbacks,
    })
