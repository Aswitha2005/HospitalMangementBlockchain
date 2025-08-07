from django.shortcuts import render, redirect
from django.contrib import messages
from .models import *
from django.db.models import Q
from django.db import connection
from django.http import JsonResponse
from django.db.models import Sum
import datetime
from ecdsa import SigningKey, SECP256k1
from cryptography.hazmat.primitives import serialization

def home(request):
	return render(request,'index.html',{})
def dashboard(request):
	today = datetime.datetime.now()
	a = today.day
	b = today.year
	c = today.month
	detail = Disease_Detail.objects.filter(date=datetime.date(b, c, a))
	return render(request,'dashboard.html',{'detail':detail})
def admin_dashboard(request):
	return render(request,'admin_dashboard.html',{})
def disease_alert(request):
	detail = Disease_Detail.objects.all().order_by('-id')
	return render(request,'disease_alert.html',{'detail':detail})
def cdisease_alert(request):
	detail = Disease_Detail.objects.all().order_by('-id')
	return render(request,'cdisease_alert.html',{'detail':detail})
def doctor_register(request):
	if request.method == 'POST':
		h__name = request.POST.get('hname')
		d_name = request.POST.get('dname')
		email = request.POST.get('email')
		uname = request.POST.get('uname')
		psw = request.POST.get('psw')
		degree = request.POST.get('degree')
		spec = request.POST.get('spec')
		pnum = request.POST.get('pnum')
		dlnum = request.POST.get('dlnum')
		hlnum = request.POST.get('hlnum')
		country = request.POST.get('country')
		state = request.POST.get('state')
		city = request.POST.get('city')
		addr = request.POST.get('addr')
		doc_type = request.POST.get('doc_type')
		lic = Doctor_Detail.objects.filter(doc_license_no=dlnum,hospital_license_no=hlnum)
		if lic:
			crt = Doctor_Register.objects.create(hospital_name=h__name,doctor_name=d_name,mail=email,mobile=pnum,doc_license_no=dlnum,
			hospital_license_no=hlnum,degree=degree,specialist=spec,username=uname,password=psw,
			country=country,state=state,city=city,hospital_address=addr,doctor_type=doc_type)
			if crt:
				messages.success(request,'Registered Successfully')
		else:
			messages.success(request,'Invalid License Number')

	return render(request,'doctor_register.html',{})
def customer_register(request):
	if request.method == 'POST':
		cname = request.POST.get('cname')
		mail = request.POST.get('mail')
		num = request.POST.get('num')
		uname = request.POST.get('uname')
		psw = request.POST.get('psw')
		country = request.POST.get('country')
		state = request.POST.get('state')
		city = request.POST.get('city')
		addr = request.POST.get('addr')
		lic = Customer_Detail.objects.filter(username=uname)
		if lic:
			messages.success(request,'User Alredy Exist')
		else:
			crt = Customer_Detail.objects.create(name=cname,email=mail,username=uname,
			phone_number=num,country=country,state=state,city=city,address=addr,password=psw)
			if crt:
				messages.success(request,'Registered Successfully')
	return render(request,'customer_register.html',{})
def customer_login(request):
	if request.session.has_key('customer'):
		return redirect("customer_dashboard")
	else:
		if request.method == 'POST':
			username = request.POST.get('uname')
			password =  request.POST.get('psw')
			post = Customer_Detail.objects.filter(username=username,password=password)
			if post:
				username = request.POST.get('uname')
				request.session['customer'] = username
				a = request.session['customer']
				sess = Customer_Detail.objects.only('id').get(username=a).id
				request.session['cus_id']=sess
				return redirect("customer_dashboard")
			else:
				messages.success(request, 'Invalid Username or Password')
	return render(request,'customer_login.html',{})
def doctor_login(request):
	if request.session.has_key('username'):
		return redirect("dashboard")
	else:
		if request.method == 'POST':
			username = request.POST.get('uname')
			password =  request.POST.get('psw')
			post = Doctor_Register.objects.filter(username=username,password=password)
			if post:
				username = request.POST.get('uname')
				request.session['username'] = username
				a = request.session['username']
				sess = Doctor_Register.objects.only('id').get(username=a).id
				request.session['doc_id']=sess
				return redirect("dashboard")
			else:
				messages.success(request, 'Invalid Username or Password')
	return render(request,'doctor_login.html',{})
def add_visiting_hour(request):
	if request.session.has_key('username'):
		if request.method == 'POST':
			hospital_id = request.POST.get('hospital_id')
			ids = Doctor_Register.objects.get(id=int(hospital_id))
			vh = request.POST.get('vweekday')
			vw = request.POST.get('vweekend')
			ow = request.POST.get('onweekday')
			oe = request.POST.get('onweekend')
			crt = Visiting_Detail.objects.create(hospital_id=ids,visiting_hour_weekdays=vh,visiting_hour_weekend=vw,
			visiting_hour_online_weekdays=ow,visiting_hour_online_weekend=oe)
			if crt:
				messages.success(request,'Visiting Hours Added Successfully')
		return render(request,'add_visiting_hour.html',{})
	else:
		return render(request,'doctor_login.html',{})
def view_visiting_hours(request):
	if request.session.has_key('username'):
		hospital_id = request.session['doc_id']
		visiting_hours = Visiting_Detail.objects.filter(hospital_id=hospital_id)
		return render(request,'view_visiting_hours.html',{'visiting_hours':visiting_hours})
	else:
		return render(request,'doctor_login.html',{})
def edit_visiting(request,pk):
	if request.session.has_key('username'):
		Visiting = Visiting_Detail.objects.filter(id=pk)
		if request.method == 'POST':
			vh = request.POST.get('vweekday')
			vw = request.POST.get('vweekend')
			ow = request.POST.get('onweekday')
			oe = request.POST.get('onweekend')
			crt = Visiting_Detail.objects.filter(id=pk).update(visiting_hour_weekdays=vh,visiting_hour_weekend=vw,
			visiting_hour_online_weekdays=ow,visiting_hour_online_weekend=oe)
			if crt:
				messages.success(request,'Visiting Hours Updated Successfully')
		return render(request,'edit_visiting.html',{'Visiting':Visiting})
	else:
		return render(request,'doctor_login.html',{})
def delete_visiting(request,pk):
	if request.session.has_key('username'):
		Visiting = Visiting_Detail.objects.filter(id=pk).delete()
		return redirect('view_visiting_hours')
	else:
		return render(request,'doctor_login.html',{})
def appointment(request):
	hospital_id = request.session['doc_id']
	v_hr = Appointment.objects.filter(hospital_id=int(hospital_id))
	return render(request,'appointment.html',{'v_hr':v_hr})
def customer_dashboard(request):
	today = datetime.datetime.now()
	a = today.day
	b = today.year
	c = today.month
	detail = Disease_Detail.objects.filter(date=datetime.date(b, c, a))
	return render(request,'customer_dashboard.html',{'detail':detail})
def search_doctor(request):
	if request.GET.get('search'):
		a = request.GET.get('search')
		doctor_details = Doctor_Register.objects.filter(city=a) 
		visting_hour = Visiting_Detail.objects.filter(hospital_id__in=Doctor_Register.objects.filter(city=a))
		return render(request,'search_doctor.html',{'doctor_details':doctor_details,'a':visting_hour})
	else:
		return render(request,'search_doctor.html',{})
def logout(request):
    try:
        del request.session['username']
    except:
     pass
    return render(request, 'doctor_login.html', {})
def customer_logout(request):
    try:
        del request.session['customer']
    except:
     pass
    return render(request, 'customer_login.html', {})

def appoint(request):
	if request.GET.get('id'):
		ids = request.GET.get('id')
		cus_id = request.session['cus_id']
		cid = Customer_Detail.objects.get(id=int(cus_id))
		host_id = Doctor_Register.objects.get(id=int(ids))
		if request.method == 'POST':
			a = request.POST.get('pname')
			b = request.POST.get('proble')
			c = request.POST.get('vdate')
			d = request.POST.get('vtime')
			ins =  Appointment.objects.create(hospital_id=host_id,customer_id=cid,pet_name=a,problem=b,
			visiting_date=c,visiting_time=d,status='')
			if ins:
				messages.success(request,'Appointment Booked')
		return render(request, 'appoint.html', {})
	else:
		return render(request,'search_doctor',{})
def customer_appointments(request):
	if request.session.has_key('customer'):
		cus_id = request.session['cus_id']
		appointment = Appointment.objects.filter(customer_id=cus_id)
		return render(request,'customer_appointments.html',{'appointment':appointment})
	else:
		return render(request,'customer_login.html',{})

def update_status(request,pk):
	upd = Appointment.objects.filter(id=pk).update(status='book')
	return redirect('appointment')
def cancel_app(request,pk):
	upd = Appointment.objects.filter(id=pk).update(status='cancel')
	return redirect('appointment')
def customer_appointments(request):
	if request.session.has_key('customer'):
		cus_id = request.session['cus_id']
		appointment = Appointment.objects.filter(customer_id=cus_id)
		return render(request,'customer_appointments.html',{'appointment':appointment})
	else:
		return render(request,'customer_login.html',{})
def search_patient(request):
	if request.session.has_key('username'):
		doc_id = request.session['doc_id']
		detail = Patient_Detail.objects.filter(doc_name=int(doc_id)).order_by('-id')
		if request.method == 'GET':
			ids = request.GET.get('search')
			row = Patient_Detail.objects.filter(patient_id=ids).order_by('-id')
		return render(request,'search_patient.html',{'detail':detail,'row':row})
	else:
		return render(request,'doctor_login.html',{})



private_key = SigningKey.generate(curve=SECP256k1)

# Generate Public Key from Private Key
public_key = private_key.get_verifying_key()

# Serialize keys to save or display
private_key_pem = private_key.to_pem().decode('utf-8')  # PEM format for private key
public_key_pem = public_key.to_pem().decode('utf-8')    # PEM format for public key

# Remove the headers and footers
def remove_pem_headers(pem_key):
    """Remove headers and footers from a PEM key."""
    lines = pem_key.splitlines()
    base64_key = "\n".join(line for line in lines if not line.startswith("-----"))
    return base64_key

# Cleaned keys
cleaned_private_key = remove_pem_headers(private_key_pem)
cleaned_public_key = remove_pem_headers(public_key_pem)


def add_patient(request):
	if request.session.has_key('username'):
		doc_id = request.session['doc_id']
		doctor_id=Doctor_Register.objects.get(id=int(doc_id))
		pat_id = Customer_Detail.objects.all()
		if request.method == 'POST':
			patient_name = request.POST.get('patient_name')
			user_id = Customer_Detail.objects.get(id=int(patient_name))
			mobile = request.POST.get('mobile')
			address = request.POST.get('address')
			image = request.FILES['img']
			main_disease = request.POST.get('main_disease')
			crt = Patient_Detail.objects.create(patient_name=user_id,mobile=mobile,address=address,image=image,main_disease=main_disease,doc_name=doctor_id)
			if crt:
				messages.success(request,'Patient Detail Added Successfully')
		return render(request,'add_patient.html',{'pat_id':pat_id})
	else:
		return render(request,'doctor_login.html',{})
def add_report(request,pk,pid):
	if request.session.has_key('username'):
		doc_id = request.session['doc_id']
		pat_id = Doctor_Register.objects.get(id=int(doc_id))
		patient_id=Customer_Detail.objects.get(id=pk)
		p_id=Patient_Detail.objects.get(id=pid)
		if request.method == 'POST':
			disease_name = request.POST.get('disease_name')
			problem = request.POST.get('problem')
			visiting_date = request.POST.get('visiting_date')
			follow_up_date = request.POST.get('follow_up_date')
			report = request.FILES['report']
			prescription = request.FILES['prescription']
			crt = Report_Detail.objects.create(problem=problem,disease_name=disease_name,visiting_date=visiting_date,
			follow_up_date=follow_up_date,report=report,prescription=prescription,Pid=p_id,patient_id=patient_id,doctor_id=pat_id)
			if crt:
				messages.success(request,'Patient Report Detail Added Successfully')
		return render(request,'add_report.html',{})
	else:
		return render(request,'doctor_login.html',{})
def view_report(request,pk):
	if request.session.has_key('username'):
		doc_id = request.session['doc_id']
		detail = Report_Detail.objects.filter(Pid=pk)
		if request.method == 'GET':
			ids = request.GET.get('search')
			row = Report_Detail.objects.filter(visiting_date=ids)
		return render(request,'view_report.html',{'detail':detail,'row':row})
	else:
		return render(request,'doctor_login.html',{})
def patient_report(request):
	if request.session.has_key('customer'):
		doc_id = request.session['cus_id']
		detail = Report_Detail.objects.filter(patient_id=int(doc_id))
		if request.method == 'GET':
			ids = request.GET.get('search')
			row = Report_Detail.objects.filter(visiting_date=ids)
		return render(request,'patient_report.html',{'detail':detail,'row':row})
	else:
		return render(request,'customer_login.html',{})
def send_doc(request):
	if request.session.has_key('username'):
		doc_id = request.session['doc_id']
		detail = Patient_Detail.objects.filter(doc_name=int(doc_id))
		return render(request,'send_doc.html',{'detail':detail})
	else:
		return render(request,'doctor_login.html',{})
def doctor_list(request,pk):
	if request.session.has_key('username'):
		doc_id = request.session['doc_id']
		detail = Doctor_Register.objects.all()
		return render(request,'doctor_list.html',{'detail':detail,'pk':pk})
	else:
		return render(request,'doctor_login.html',{})




def send_data(request,pk,p_id):
	if request.session.has_key('username'):
		pat_id = Patient_Detail.objects.get(id=p_id)
		doc_id = Doctor_Register.objects.get(id=pk)
		# Generate Private Key
		private_key = SigningKey.generate(curve=SECP256k1)

		# Generate Public Key from Private Key
		public_key = private_key.get_verifying_key()

		# Serialize keys to save or display
		private_key_pem = private_key.to_pem().decode('utf-8')  # PEM format for private key
		public_key_pem = public_key.to_pem().decode('utf-8')    # PEM format for public key

		# Remove the headers and footers
		def remove_pem_headers(pem_key):
		    """Remove headers and footers from a PEM key."""
		    lines = pem_key.splitlines()
		    base64_key = "\n".join(line for line in lines if not line.startswith("-----"))
		    return base64_key

		# Cleaned keys
		cleaned_private_key = remove_pem_headers(private_key_pem)
		cleaned_public_key = remove_pem_headers(public_key_pem)
		crt = Send_to_blockchain.objects.create(patient_id=pat_id,doctor_id=doc_id,status='SentEthereum',view_count='0',
		public_key=cleaned_public_key,private_key=cleaned_private_key)

		if crt:
			
			return render(request,'send.html',{})
		return render(request,'send_data.html',{})
	else:
		return render(request,'doctor_login.html',{})
def received_data(request):
	if request.session.has_key('username'):
		doc_id = request.session['doc_id']
		detail = Send_to_blockchain.objects.filter(doctor_id=int(doc_id))
		return render(request,'received_data.html',{'detail':detail})
	else:
		return render(request,'doctor_login.html',{})
def sent_data_doc(request):
	if request.session.has_key('username'):
		doc_id = request.session['doc_id']
		detail = Send_to_blockchain.objects.filter(doctor_id=int(doc_id))
		return render(request,'received_data.html',{'detail':detail})
	else:
		return render(request,'doctor_login.html',{})



import json
from web3 import Web3

# Ethereum connection setup (e.g., Infura endpoint)

# Private key (replace with your actual private key for testing)
private_key = "0x5c7a3f347ba9b75a213dc51c1b7b87a8f7358a16be45e77c960415f0b72b2c98"

# Instantiate Web3
web3 = Web3()

# Derive the wallet address from the private key
account = web3.eth.account.privateKeyToAccount(private_key)

# Print the address derived from the private key
print("Address derived from private key:", account.address)


infura_url = "https://sepolia.infura.io/v3/a12201ab8b344e91b15ef6aa79b78e9c"
web3 = Web3(Web3.HTTPProvider(infura_url))

if not web3.isConnected():
    raise Exception("Unable to connect to Ethereum network")

# Contract details
contract_address = "0xd2a5bC10698FD955D1Fe6cb468a17809A08fd005"  # Replace with your contract address
abi = json.loads('''[
    {
        "inputs": [
            {"internalType": "string", "name": "_patientId", "type": "string"},
            {"internalType": "string", "name": "_patientName", "type": "string"},
            {"internalType": "string", "name": "_mobile", "type": "string"},
            {"internalType": "string", "name": "_addressInfo", "type": "string"},
            {"internalType": "string", "name": "_mainDisease", "type": "string"},
            {"internalType": "string", "name": "_doctorName", "type": "string"}
        ],
        "name": "storePatient",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    }
]''')  # Replace with your contract's ABI

contract = web3.eth.contract(address=contract_address, abi=abi)


# Sign the transaction using the private key
def send_patient_to_blockchain(patient, private_key):
    # Derive wallet address from private key
    account = web3.eth.account.privateKeyToAccount(private_key)
    wallet_address = account.address  # Use this wallet address
    
    transaction = contract.functions.storePatient(
        patient.patient_id,
        patient.patient_name.name,  # Assuming `patient_name` is a related object, like `Customer_Detail`
        patient.mobile,
        patient.address,
        patient.main_disease or "",  # Main disease might be None
        patient.doc_name.doctor_name if patient.doc_name else "Unknown"
    ).buildTransaction({
        'from': wallet_address,  # Use wallet_address derived from private key
        'nonce': web3.eth.get_transaction_count(wallet_address),
        'gas': 2000000,
        'gasPrice': web3.toWei('50', 'gwei')
    })

    # Sign the transaction
    signed_tx = web3.eth.account.sign_transaction(transaction, private_key)

    # Send the transaction
    tx_hash = web3.eth.send_raw_transaction(signed_tx.rawTransaction)

    # Return the transaction hash
    return web3.toHex(tx_hash)


def send_patient_detail(request, pk):
    patient = Patient_Detail.objects.get(id=pk)
    patient_data = {
        "patient_id": patient.pk,
        "patient_name": patient.patient_name.name,
        "mobile": patient.mobile,
        "address": patient.address,
        "main_disease": patient.main_disease,
        "doctor_name": patient.doc_name.doctor_name if patient.doc_name else "Unknown"
    }

    tx_hash = send_patient_to_blockchain(patient_data,private_key)
    return render(request, "send_confirmation.html", {"tx_hash": tx_hash})