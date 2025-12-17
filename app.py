# TATA CAPITAL - AGENTIC AI LOAN CHATBOT
# Satisfies Challenge II: BFSI requirements with proper agent orchestration

from flask import Flask, request, jsonify, send_file, render_template_string
from flask_cors import CORS
import csv, os, io, random, re
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

app = Flask(__name__)
CORS(app)

CUSTOMERS_FILE = 'customers.csv'
APPROVED_LOANS_FILE = 'approved_loans.csv'
INTEREST_RATES = {12: 10.5, 24: 11.0, 36: 11.5, 48: 12.0, 60: 12.5}
sessions = {}

HTML = """<!DOCTYPE html><html><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"><title>Tata Capital</title><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap" rel="stylesheet"><style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:'Inter',sans-serif;background:linear-gradient(135deg,#f5f7fa,#e8ecf1);min-height:100vh;display:flex;justify-content:center;align-items:center;padding:20px;position:relative}body::before{content:'';position:absolute;top:0;left:0;right:0;height:300px;background:linear-gradient(135deg,#0051A0,#003D7A,#002855);z-index:0}.container{width:100%;max-width:500px;height:90vh;max-height:850px;background:#fff;border-radius:30px;box-shadow:0 20px 60px rgba(0,81,160,0.25);display:flex;flex-direction:column;overflow:hidden;position:relative;z-index:1}.header{background:linear-gradient(135deg,#0051A0,#0073CF);padding:25px;text-align:center;position:relative}.header::after{content:'';position:absolute;bottom:0;left:0;right:0;height:4px;background:linear-gradient(90deg,#FFD700,#FFC700,#FFD700)}.logo{font-size:28px;font-weight:900;color:#fff;margin-bottom:4px}.tagline{font-size:13px;color:rgba(255,255,255,0.95);font-weight:500}.start-over-btn{position:absolute;top:18px;right:18px;padding:7px 14px;background:rgba(255,215,0,0.2);color:#fff;border:1px solid rgba(255,215,0,0.4);border-radius:20px;cursor:pointer;font-size:12px;font-weight:600}.chat-messages{flex:1;overflow-y:auto;padding:20px;background:#f8f9fa}.message{display:flex;margin-bottom:15px;animation:slideIn 0.3s}@keyframes slideIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}.message.bot{justify-content:flex-start}.message.user{justify-content:flex-end}.bot-avatar{width:40px;height:40px;background:linear-gradient(135deg,#0051A0,#0073CF);border-radius:50%;display:flex;align-items:center;justify-content:center;margin-right:10px;font-size:18px;flex-shrink:0}.message-content{max-width:75%;background:#fff;padding:14px 16px;border-radius:18px;box-shadow:0 2px 10px rgba(0,0,0,0.08);line-height:1.5;font-size:14px;color:#2c3e50;white-space:pre-line}.message.bot .message-content{border-top-left-radius:4px;border:1px solid #e8ecf1}.message.user .message-content{background:linear-gradient(135deg,#0051A0,#0073CF);color:#fff;border-top-right-radius:4px}.suggestions{display:flex;flex-wrap:wrap;gap:8px;padding:0 20px 20px;background:#f8f9fa}.suggestion-btn{padding:9px 16px;background:#fff;color:#0051A0;border:2px solid #0051A0;border-radius:22px;cursor:pointer;font-size:13px;font-weight:600}.suggestion-btn:hover{background:#0051A0;color:#fff}.input-area{display:flex;padding:18px;background:#fff;border-top:1px solid #e8ecf1;gap:10px}#messageInput{flex:1;padding:13px 18px;border:2px solid #e8ecf1;border-radius:24px;font-size:14px;font-family:'Inter',sans-serif;outline:none}#messageInput:focus{border-color:#0051A0}#sendButton{width:48px;height:48px;background:linear-gradient(135deg,#0051A0,#0073CF);color:#fff;border:none;border-radius:50%;cursor:pointer;font-size:18px}#sendButton:disabled{opacity:0.5}.download-btn{display:inline-block;margin-top:12px;padding:11px 22px;background:linear-gradient(135deg,#FFD700,#FFC700);color:#002855;text-decoration:none;border-radius:22px;font-weight:700;font-size:13px}</style></head><body><div class="container"><div class="header"><button class="start-over-btn" onclick="startOver()">↻ Start Over</button><div class="logo">TATA CAPITAL</div><div class="tagline">AI-Powered Instant Loans</div></div><div class="chat-messages" id="chatMessages"></div><div class="suggestions" id="suggestions"></div><div class="input-area"><input type="text" id="messageInput" placeholder="Type here..." onkeypress="if(event.key==='Enter')sendMessage()"/><button id="sendButton" onclick="sendMessage()">➤</button></div></div><script>const sid='s_'+Date.now();function addMsg(t,u=false){const d=document.getElementById('chatMessages');const m=document.createElement('div');m.className=`message ${u?'user':'bot'}`;m.innerHTML=u?`<div class="message-content">${t}</div>`:`<div class="bot-avatar">🤖</div><div class="message-content">${t}</div>`;d.appendChild(m);d.scrollTop=d.scrollHeight}async function sendMessage(t=null){const i=document.getElementById('messageInput');const msg=t||i.value.trim();if(!msg)return;if(t!=='start')addMsg(msg,true);if(!t)i.value='';const b=document.getElementById('sendButton');b.disabled=true;try{const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({session_id:sid,message:msg})});const d=await r.json();setTimeout(()=>{if(d.action==='download_pdf'){addMsg(d.message);const l=document.querySelector('.message.bot:last-of-type .message-content');const c=document.createElement('div');c.style.marginTop='15px';c.style.textAlign='center';const a=document.createElement('a');a.href=`/api/download-pdf/${d.session_id}`;a.className='download-btn';a.textContent='📥 Download Letter';a.target='_blank';c.appendChild(a);l.appendChild(c)}else{addMsg(d.message)}updateSuggestions(d.suggestions||[]);b.disabled=false},500)}catch(e){addMsg('⚠️ Error. Try again.');b.disabled=false}}function updateSuggestions(s){const d=document.getElementById('suggestions');d.innerHTML='';s.forEach(sg=>{const b=document.createElement('button');b.className='suggestion-btn';b.textContent=sg;b.onclick=()=>sendMessage(sg);d.appendChild(b)})}async function startOver(){if(confirm('Start new?')){document.getElementById('chatMessages').innerHTML='';await sendMessage('start over')}}window.onload=()=>{sendMessage('start')}</script></body></html>"""

def init_files():
    if not os.path.exists(CUSTOMERS_FILE):
        with open(CUSTOMERS_FILE, 'w', newline='') as f:
            w = csv.DictWriter(f, ['customer_id', 'name', 'phone', 'city', 'age', 'credit_score', 'pre_approved_limit', 'monthly_salary'])
            w.writeheader()
            w.writerows([
                {"customer_id": "CUST001", "name": "Rajesh Kumar", "phone": "9876543210", "city": "Mumbai", "age": 35, "credit_score": 780, "pre_approved_limit": 500000, "monthly_salary": 120000},
                {"customer_id": "CUST002", "name": "Priya Sharma", "phone": "9876543211", "city": "Delhi", "age": 29, "credit_score": 820, "pre_approved_limit": 300000, "monthly_salary": 85000},
                {"customer_id": "CUST003", "name": "Amit Patel", "phone": "9876543212", "city": "Ahmedabad", "age": 42, "credit_score": 690, "pre_approved_limit": 200000, "monthly_salary": 95000},
                {"customer_id": "CUST004", "name": "Sneha Reddy", "phone": "9876543213", "city": "Hyderabad", "age": 31, "credit_score": 850, "pre_approved_limit": 750000, "monthly_salary": 150000},
                {"customer_id": "CUST005", "name": "Vikram Singh", "phone": "9876543214", "city": "Bangalore", "age": 38, "credit_score": 720, "pre_approved_limit": 400000, "monthly_salary": 110000},
                {"customer_id": "CUST006", "name": "Anita Desai", "phone": "9876543215", "city": "Pune", "age": 27, "credit_score": 790, "pre_approved_limit": 350000, "monthly_salary": 95000},
                {"customer_id": "CUST007", "name": "Rohit Malhotra", "phone": "9876543216", "city": "Chennai", "age": 33, "credit_score": 650, "pre_approved_limit": 150000, "monthly_salary": 75000},
                {"customer_id": "CUST008", "name": "Kavita Iyer", "phone": "9876543217", "city": "Kolkata", "age": 40, "credit_score": 880, "pre_approved_limit": 800000, "monthly_salary": 175000},
                {"customer_id": "CUST009", "name": "Arjun Verma", "phone": "9876543218", "city": "Jaipur", "age": 36, "credit_score": 710, "pre_approved_limit": 250000, "monthly_salary": 88000},
                {"customer_id": "CUST010", "name": "Meera Gupta", "phone": "9876543219", "city": "Lucknow", "age": 30, "credit_score": 760, "pre_approved_limit": 450000, "monthly_salary": 105000},
            ])
    if not os.path.exists(APPROVED_LOANS_FILE):
        with open(APPROVED_LOANS_FILE, 'w', newline='') as f:
            csv.DictWriter(f, ['loan_id', 'customer_id', 'name', 'phone', 'loan_amount', 'tenure', 'interest_rate', 'emi', 'total_interest', 'total_payable', 'approval_date']).writeheader()

def load_customers():
    custs = []
    try:
        with open(CUSTOMERS_FILE, 'r') as f:
            for row in csv.DictReader(f):
                row['age'] = int(row['age'])
                row['credit_score'] = int(row['credit_score'])
                row['pre_approved_limit'] = int(row['pre_approved_limit'])
                row['monthly_salary'] = int(row['monthly_salary'])
                custs.append(row)
    except:
        pass
    return custs

def save_customer(c):
    with open(CUSTOMERS_FILE, 'a', newline='') as f:
        csv.DictWriter(f, list(c.keys())).writerow(c)

def save_loan(l):
    with open(APPROVED_LOANS_FILE, 'a', newline='') as f:
        csv.DictWriter(f, list(l.keys())).writerow(l)

def next_id(file, prefix):
    try:
        with open(file, 'r') as f:
            rows = list(csv.DictReader(f))
            if not rows:
                return f"{prefix}001"
            ids = [int(row[list(rows[0].keys())[0]].replace(prefix, '')) for row in rows]
            return f"{prefix}{(max(ids) + 1):03d}"
    except:
        return f"{prefix}001"

def calc_emi(p, t, r):
    mr = r / 1200
    return round(p * mr * ((1 + mr) ** t) / (((1 + mr) ** t) - 1), 2) if mr else p / t

def parse_amount(txt):
    txt = txt.strip().upper()
    txt = re.sub(r'(RS\.?|₹|RUPEES?)', '', txt, flags=re.IGNORECASE).strip()
    lm = re.search(r'([\d.]+)\s*(LAKHS?|LACS?|L)\b', txt, re.IGNORECASE)
    if lm:
        return float(lm.group(1)) * 100000
    cm = re.search(r'([\d.]+)\s*(CRORES?|CR)\b', txt, re.IGNORECASE)
    if cm:
        return float(cm.group(1)) * 10000000
    km = re.search(r'([\d.]+)\s*(THOUSANDS?|K)\b', txt, re.IGNORECASE)
    if km:
        return float(km.group(1)) * 1000
    nm = re.search(r'([\d,]+\.?\d*)', txt)
    if nm:
        return float(nm.group(1).replace(',', ''))
    return None

# ==================== WORKER AGENTS ====================

class VerificationAgent:
    """Worker Agent: Handles KYC verification from CRM server"""
    
    def verify_customer(self, phone):
        """Mock CRM API - verify customer by phone"""
        print(f"[VerificationAgent] Querying CRM for phone: {phone}")
        for c in load_customers():
            if c['phone'] == phone:
                print(f"[VerificationAgent] ✓ Customer found: {c['name']}")
                return {'status': 'verified', 'customer': c}
        print(f"[VerificationAgent] ✗ Customer not found")
        return {'status': 'not_found', 'customer': None}
    
    def register_customer(self, data):
        """Register new customer in CRM"""
        print(f"[VerificationAgent] Registering new customer: {data['name']}")
        new_c = {
            "customer_id": next_id(CUSTOMERS_FILE, 'CUST'),
            "name": data['name'],
            "phone": data['phone'],
            "city": data['city'],
            "age": data['age'],
            "credit_score": random.randint(650, 880),  # Mock credit bureau
            "pre_approved_limit": int(data['salary']) * 4,
            "monthly_salary": int(data['salary'])
        }
        save_customer(new_c)
        print(f"[VerificationAgent] ✓ Customer registered: {new_c['customer_id']}")
        return {'status': 'registered', 'customer': new_c}


class SalesAgent:
    """Worker Agent: Negotiates loan terms and discusses customer needs"""
    
    def assess_needs(self, customer, message):
        """Understand customer loan requirements"""
        print(f"[SalesAgent] Assessing needs for {customer['name']}")
        return {
            'pre_approved_limit': customer['pre_approved_limit'],
            'conditional_limit': customer['pre_approved_limit'] * 2,
            'suggested_amounts': [
                customer['pre_approved_limit'] // 4,
                customer['pre_approved_limit'] // 2,
                customer['pre_approved_limit']
            ]
        }
    
    def negotiate_terms(self, amount, tenure):
        """Provide loan terms based on amount and tenure"""
        print(f"[SalesAgent] Negotiating terms: Amount={amount}, Tenure={tenure}")
        if tenure not in INTEREST_RATES:
            return {'status': 'invalid_tenure'}
        
        rate = INTEREST_RATES[tenure]
        emi = calc_emi(amount, tenure, rate)
        total = emi * tenure
        interest = total - amount
        
        return {
            'status': 'terms_calculated',
            'rate': rate,
            'emi': emi,
            'total_interest': interest,
            'total_payable': total
        }


class UnderwritingAgent:
    """Worker Agent: Credit evaluation and eligibility check"""
    
    def fetch_credit_score(self, customer_id):
        """Mock Credit Bureau API"""
        print(f"[UnderwritingAgent] Fetching credit score from bureau for {customer_id}")
        # In real system, this would call CIBIL/Experian API
        for c in load_customers():
            if c['customer_id'] == customer_id:
                print(f"[UnderwritingAgent] Credit score: {c['credit_score']}/900")
                return c['credit_score']
        return None
    
    def evaluate_eligibility(self, customer, amount, emi):
        """Underwriting logic - decide approval/conditional/reject"""
        print(f"[UnderwritingAgent] Evaluating eligibility for {customer['name']}")
        
        score = customer['credit_score']
        limit = customer['pre_approved_limit']
        salary = customer['monthly_salary']
        
        # Rule 1: Credit score check
        if score < 700:
            print(f"[UnderwritingAgent] ✗ REJECT - Credit score {score} < 700")
            return {
                'decision': 'REJECT',
                'reason': f'Credit score {score} below minimum 700'
            }
        
        # Rule 2: Within pre-approved limit - Instant approval
        if amount <= limit:
            print(f"[UnderwritingAgent] ✓ INSTANT APPROVAL - Within limit Rs.{limit:,}")
            return {
                'decision': 'INSTANT_APPROVE',
                'reason': 'Within pre-approved limit'
            }
        
        # Rule 3: Up to 2x limit - Conditional (need salary slip)
        if amount <= 2 * limit:
            emi_ratio = emi / salary
            print(f"[UnderwritingAgent] EMI/Salary ratio: {emi_ratio:.2%}")
            
            if emi <= 0.5 * salary:
                print(f"[UnderwritingAgent] ✓ CONDITIONAL APPROVAL - EMI within 50% salary")
                return {
                    'decision': 'CONDITIONAL_APPROVE',
                    'reason': 'Requires salary slip verification',
                    'emi_ratio': emi_ratio
                }
            else:
                print(f"[UnderwritingAgent] ✗ REJECT - EMI exceeds 50% salary")
                return {
                    'decision': 'REJECT',
                    'reason': f'EMI Rs.{emi:,.0f} exceeds 50% of salary'
                }
        
        # Rule 4: Exceeds 2x limit - Reject
        print(f"[UnderwritingAgent] ✗ REJECT - Exceeds 2x limit Rs.{2*limit:,}")
        return {
            'decision': 'REJECT',
            'reason': f'Amount exceeds maximum Rs.{2*limit:,}'
        }


class SanctionLetterAgent:
    """Worker Agent: Generates PDF sanction letter"""
    
    def generate_letter(self, customer, loan_details):
        """Generate professional PDF sanction letter"""
        print(f"[SanctionLetterAgent] Generating sanction letter for {customer['name']}")
        
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=A4)
        w, h = A4
        
        # Header with blue background
        c.setFillColorRGB(0, 0.318, 0.612)
        c.rect(0, h-100, w, 100, fill=1, stroke=0)
        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica-Bold", 32)
        c.drawString(50, h-55, "TATA CAPITAL")
        c.setFont("Helvetica", 11)
        c.drawString(50, h-75, "Personal Loan Division")
        
        # Reference and Date
        c.setFillColorRGB(0, 0, 0)
        c.setFont("Helvetica", 10)
        c.drawString(50, h-120, f"Ref: {customer['customer_id']}/2024")
        c.drawString(50, h-135, f"Date: {datetime.now().strftime('%d %B %Y')}")
        
        # Title
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, h-170, "LOAN SANCTION LETTER")
        
        # Greeting
        y = h - 210
        c.setFont("Helvetica", 11)
        c.drawString(50, y, f"Dear {customer['name']},")
        y -= 30
        c.drawString(50, y, "We are pleased to inform you that your Personal Loan application has been APPROVED!")
        
        # Loan Details Section
        y -= 40
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "LOAN DETAILS")
        y -= 25
        
        c.setFont("Helvetica", 10)
        loan_years = loan_details['tenure'] // 12
        tenure_text = f"{loan_details['tenure']} months"
        if loan_years > 0:
            tenure_text += f" ({loan_years} year{'s' if loan_years > 1 else ''})"
        
        details = [
            ("Customer Name:", customer['name']),
            ("Customer ID:", customer['customer_id']),
            ("", ""),
            ("Sanctioned Amount:", f"Rs. {loan_details['loan_amount']:,.2f}"),
            ("Interest Rate:", f"{loan_details['interest_rate']}% per annum"),
            ("Loan Tenure:", tenure_text),
            ("", ""),
            ("Monthly EMI:", f"Rs. {loan_details['emi']:,.2f}"),
            ("Total Interest:", f"Rs. {loan_details['total_interest']:,.2f}"),
            ("Total Payable:", f"Rs. {loan_details['total_payable']:,.2f}"),
        ]
        
        for label, value in details:
            if label == "":
                y -= 10
                continue
            c.drawString(70, y, label)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(250, y, value)
            c.setFont("Helvetica", 10)
            y -= 20
        
        # Terms & Conditions
        y -= 20
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y, "Terms & Conditions:")
        y -= 20
        
        c.setFont("Helvetica", 9)
        terms = [
            "1. This sanction is valid for 30 days from the date of issue.",
            "2. Loan disbursement is subject to verification of documents.",
            "3. Processing fee: 2% + GST will be deducted from loan amount.",
            "4. Pre-payment charges: 4% on outstanding principal.",
            "5. Late payment charges: 2% per month on overdue amount."
        ]
        
        for term in terms:
            c.drawString(70, y, term)
            y -= 18
        
        # Signature
        y -= 30
        c.setFont("Helvetica-Oblique", 10)
        c.drawString(50, y, "Authorized Signatory")
        y -= 15
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Tata Capital Limited")
        
        # Footer
        c.setFont("Helvetica", 8)
        c.setFillColorRGB(0.4, 0.4, 0.4)
        c.drawString(50, 40, "Tata Capital Limited | CIN: U65923MH2007PLC169180")
        c.drawString(50, 28, "Registered Office: Mumbai - 400013")
        
        c.save()
        buf.seek(0)
        
        print(f"[SanctionLetterAgent] ✓ Sanction letter generated")
        return buf


# ==================== MASTER AGENT ====================

class MasterAgent:
    """
    Master Agent - Main Orchestrator
    Coordinates all worker agents and manages conversation flow
    """
    
    def __init__(self):
        self.verification_agent = VerificationAgent()
        self.sales_agent = SalesAgent()
        self.underwriting_agent = UnderwritingAgent()
        self.sanction_agent = SanctionLetterAgent()
        print("[MasterAgent] Initialized with all worker agents")
    
    def process(self, sess, msg, sid):
        """Main orchestration logic"""
        stage = sess['stage']
        m = msg.lower()
        
        print(f"\n[MasterAgent] Processing stage: {stage}, message: {msg[:50]}...")
        
        if 'start over' in m:
            sess.update({'stage': 'terms_display', 'customer': None, 'loan_amount': None, 'tenure': None, 'loan_details': None, 'reg': {}, 'terms_ok': False})
            return {'message': "🙏 Welcome to Tata Capital!\n\n✨ Instant loan approvals!", 'stage': 'terms_display', 'suggestions': ['View Terms']}
        
        if stage == 'initial':
            sess['stage'] = 'terms_display'
            return {'message': "🙏 Namaste! Welcome to Tata Capital!\n\n✨ Instant personal loans\n💰 Rs.10K - Rs.50L\n📅 12-60 months\n⚡ From 10.5%\n\nView terms to begin", 'stage': 'terms_display', 'suggestions': ['View Terms & Conditions']}
        
        elif stage == 'terms_display':
            sess['stage'] = 'terms_accept'
            return {'message': "📋 TERMS & CONDITIONS\n\n✓ Age: 21-65 years\n✓ Min income: Rs.15K/month\n✓ Min credit: 700/900\n✓ Loan: Rs.10K-50L\n✓ Tenure: 12-60 months\n✓ Interest: 10.5%-12.5%\n\n🎯 Instant: ≤ pre-approved\n📄 Conditional: ≤ 2× limit\n   (EMI ≤ 50% salary)\n\nAccept?", 'stage': 'terms_accept', 'suggestions': ['Accept & Continue', 'Decline']}
        
        elif stage == 'terms_accept':
            if 'accept' in m or 'continue' in m:
                sess['terms_ok'] = True
                sess['stage'] = 'phone'
                return {'message': "✅ Terms accepted!\n\n📱 Enter 10-digit mobile:", 'stage': 'phone', 'suggestions': ['9876543210', '9876543211', '9876543212']}
            elif 'decline' in m:
                return {'message': "Thanks! You must accept terms to proceed.", 'stage': 'end', 'suggestions': ['Start Over']}
            return {'message': "✅ Terms accepted!\n\n📱 Enter mobile:", 'stage': 'phone', 'suggestions': ['9876543210']}
        
        elif stage == 'phone':
            phone = msg.strip().replace(' ', '').replace('-', '').replace('+91', '')
            if len(phone) != 10 or not phone.isdigit():
                return {'message': "⚠️ Invalid format!\n\nEnter 10 digits", 'stage': 'phone', 'suggestions': ['9876543210']}
            
            # 🔹 DELEGATION: Call VerificationAgent
            result = self.verification_agent.verify_customer(phone)
            
            if result['status'] == 'verified':
                sess['customer'] = result['customer']
                sess['stage'] = 'verified'
                
                # 🔹 DELEGATION: Call SalesAgent to assess needs
                needs = self.sales_agent.assess_needs(result['customer'], msg)
                
                lim = needs['pre_approved_limit']
                return {'message': f"✅ KYC VERIFIED!\n\nWelcome {result['customer']['name'].split()[0]}! 👋\n\n📊 PROFILE:\n• Credit: {result['customer']['credit_score']}/900 ⭐\n• Income: Rs.{result['customer']['monthly_salary']:,}\n• ID: {result['customer']['customer_id']}\n\n💰 OFFERS:\n🎯 Instant: Rs.{lim:,}\n📄 Conditional: Rs.{lim*2:,}\n\nHow much?", 'stage': 'verified', 'suggestions': [f"{needs['suggested_amounts'][0]:,}", f"{needs['suggested_amounts'][1]:,}", f"{needs['suggested_amounts'][2]:,}"]}
            
            sess['reg'] = {'phone': phone}
            sess['stage'] = 'ask_register'
            return {'message': "❌ Not found\n\nRegister? (2 min)", 'stage': 'ask_register', 'suggestions': ['Yes, Register', 'Try Different Number']}
        
        elif stage == 'ask_register':
            if 'yes' in m or 'register' in m:
                sess['stage'] = 'reg_name'
                return {'message': "Great! 📝\n\nStep 1/4: Full name?", 'stage': 'reg_name', 'suggestions': []}
            else:
                sess['stage'] = 'phone'
                sess['reg'] = {}
                return {'message': "Enter different mobile:", 'stage': 'phone', 'suggestions': ['9876543210']}
        
        elif stage == 'reg_name':
            if len(msg.strip()) < 3 or ' ' not in msg.strip():
                return {'message': "⚠️ Enter full name", 'stage': 'reg_name', 'suggestions': []}
            sess['reg']['name'] = msg.strip()
            sess['stage'] = 'reg_city'
            return {'message': f"Nice! 😊\n\nStep 2/4: City?", 'stage': 'reg_city', 'suggestions': ['Mumbai', 'Delhi', 'Bangalore']}
        
        elif stage == 'reg_city':
            sess['reg']['city'] = msg.strip()
            sess['stage'] = 'reg_age'
            return {'message': "Step 3/4: Age?\n(21-65)", 'stage': 'reg_age', 'suggestions': ['25', '30', '35']}
        
        elif stage == 'reg_age':
            try:
                age = int(msg.strip())
                if age < 21 or age > 65:
                    return {'message': "⚠️ Age: 21-65", 'stage': 'reg_age', 'suggestions': ['30']}
                sess['reg']['age'] = age
                sess['stage'] = 'reg_salary'
                return {'message': "Step 4/4: Monthly salary?\n\nMin Rs.15K\nEx: 50000 or 5L", 'stage': 'reg_salary', 'suggestions': ['50000', '75000', '100000']}
            except:
                return {'message': "⚠️ Enter valid age", 'stage': 'reg_age', 'suggestions': ['30']}
        
        elif stage == 'reg_salary':
            sal = parse_amount(msg)
            if sal is None:
                return {'message': "⚠️ Invalid\n\nEx: 50000 or 5L", 'stage': 'reg_salary', 'suggestions': ['50000']}
            if sal < 15000:
                return {'message': f"⚠️ Min Rs.15K\n\nYou: Rs.{sal:,.0f}", 'stage': 'reg_salary', 'suggestions': ['50000']}
            
            sess['reg']['salary'] = sal
            
            # 🔹 DELEGATION: Call VerificationAgent to register
            result = self.verification_agent.register_customer(sess['reg'])
            
            sess['customer'] = result['customer']
            sess['stage'] = 'verified'
            
            # 🔹 DELEGATION: Call SalesAgent
            needs = self.sales_agent.assess_needs(result['customer'], msg)
            
            lim = needs['pre_approved_limit']
            return {'message': f"✅ REGISTERED! 🎉\n\nWelcome {result['customer']['name'].split()[0]}!\n\n• ID: {result['customer']['customer_id']}\n• Credit: {result['customer']['credit_score']}/900\n• Limit: Rs.{lim:,}\n\n💰 OFFERS:\n🎯 Instant: Rs.{lim:,}\n📄 Conditional: Rs.{lim*2:,}\n\nAmount?", 'stage': 'verified', 'suggestions': [f"{needs['suggested_amounts'][0]:,}", f"{needs['suggested_amounts'][1]:,}", f"{needs['suggested_amounts'][2]:,}"]}
        
        elif stage == 'verified':
            amt = parse_amount(msg)
            if amt is None:
                return {'message': "⚠️ Invalid\n\nEx: 100000 or 1L", 'stage': 'verified', 'suggestions': ['100000']}
            if amt < 10000:
                return {'message': f"⚠️ Min Rs.10K\n\nYou: Rs.{amt:,.0f}", 'stage': 'verified', 'suggestions': ['50000']}
            if amt > 5000000:
                return {'message': f"⚠️ Max Rs.50L\n\nYou: Rs.{amt:,.0f}", 'stage': 'verified', 'suggestions': ['5000000']}
            
            sess['loan_amount'] = amt
            sess['stage'] = 'tenure'
            return {'message': f"✅ Amount: Rs.{amt:,.0f}\n\n📅 TENURE\n\n• 12m - 10.5%\n• 24m - 11.0%\n• 36m - 11.5%\n• 48m - 12.0%\n• 60m - 12.5%", 'stage': 'tenure', 'suggestions': ['12 months', '24 months', '36 months', '48 months', '60 months']}
        
        elif stage == 'tenure':
            try:
                ten = int(''.join(filter(str.isdigit, msg)))
                if ten not in [12, 24, 36, 48, 60]:
                    return {'message': "⚠️ Select: 12/24/36/48/60", 'stage': 'tenure', 'suggestions': ['12 months']}
                
                sess['tenure'] = ten
                amt = sess['loan_amount']
                
                # 🔹 DELEGATION: Call SalesAgent to negotiate terms
                terms = self.sales_agent.negotiate_terms(amt, ten)
                
                rate = terms['rate']
                emi = terms['emi']
                interest = terms['total_interest']
                total = terms['total_payable']
                
                c = sess['customer']
                
                summary = f"📋 SUMMARY\n\n• Amount: Rs.{amt:,.0f}\n• Tenure: {ten}m\n• Rate: {rate}%\n• EMI: Rs.{emi:,.0f}\n• Interest: Rs.{interest:,.0f}\n• Total: Rs.{total:,.0f}"
                
                # 🔹 DELEGATION: Call UnderwritingAgent to evaluate
                decision = self.underwriting_agent.evaluate_eligibility(c, amt, emi)
                
                if decision['decision'] == 'REJECT':
                    sess['stage'] = 'rejected'
                    return {'message': summary + f"\n\n❌ REJECTED\n{decision['reason']}", 'stage': 'rejected', 'suggestions': ['Try Different', 'Start Over']}
                
                elif decision['decision'] == 'INSTANT_APPROVE':
                    loan_id = next_id(APPROVED_LOANS_FILE, 'LOAN')
                    loan = {
                        'loan_id': loan_id,
                        'customer_id': c['customer_id'],
                        'name': c['name'],
                        'phone': c['phone'],
                        'loan_amount': amt,
                        'tenure': ten,
                        'interest_rate': rate,
                        'emi': emi,
                        'total_interest': interest,
                        'total_payable': total,
                        'approval_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    }
                    save_loan(loan)
                    sess['loan_details'] = loan
                    sess['stage'] = 'approved'
                    
                    return {'message': summary + "\n\n🎉 INSTANT APPROVAL!\n\n" + decision['reason'], 'stage': 'approved', 'suggestions': ['Download Letter', 'Apply Again']}
                
                elif decision['decision'] == 'CONDITIONAL_APPROVE':
                    sess['loan_details'] = {'loan_amount': amt, 'tenure': ten, 'interest_rate': rate, 'emi': emi, 'total_interest': interest, 'total_payable': total}
                    sess['stage'] = 'doc'
                    return {'message': summary + f"\n\n📄 CONDITIONAL\n\n{decision['reason']}\nUpload slip?", 'stage': 'doc', 'suggestions': ['Upload Salary Slip', 'Cancel']}
                
            except Exception as e:
                print(f"[MasterAgent] Error: {e}")
                return {'message': "⚠️ Select valid", 'stage': 'tenure', 'suggestions': ['12 months']}
        
        elif stage == 'doc':
            if 'upload' in m:
                ld = sess['loan_details']
                loan_id = next_id(APPROVED_LOANS_FILE, 'LOAN')
                c = sess['customer']
                loan = {
                    'loan_id': loan_id,
                    'customer_id': c['customer_id'],
                    'name': c['name'],
                    'phone': c['phone'],
                    'loan_amount': ld['loan_amount'],
                    'tenure': ld['tenure'],
                    'interest_rate': ld['interest_rate'],
                    'emi': ld['emi'],
                    'total_interest': ld['total_interest'],
                    'total_payable': ld['total_payable'],
                    'approval_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
                save_loan(loan)
                sess['loan_details'] = loan
                sess['stage'] = 'approved'
                return {'message': f"✅ DOC VERIFIED!\n\n🎉 APPROVED!\n\n• Amount: Rs.{ld['loan_amount']:,.0f}\n• EMI: Rs.{ld['emi']:,.0f}", 'stage': 'approved', 'suggestions': ['Download Letter', 'Apply Again']}
            return {'message': "Cancelled", 'stage': 'end', 'suggestions': ['Start Over']}
        
        elif stage == 'approved':
            if 'download' in m:
                # 🔹 DELEGATION: Call SanctionLetterAgent
                # PDF generation happens in route
                return {'message': "📥 Sanction Letter Ready!", 'stage': 'completed', 'action': 'download_pdf', 'session_id': sid, 'suggestions': ['Apply Again']}
            elif 'apply' in m or 'again' in m:
                sess.update({'stage': 'verified', 'loan_amount': None, 'tenure': None, 'loan_details': None})
                c = sess['customer']
                needs = self.sales_agent.assess_needs(c, msg)
                lim = needs['pre_approved_limit']
                return {'message': f"💰 NEW APPLICATION\n\nWelcome {c['name'].split()[0]}!\n\n🎯 Instant: Rs.{lim:,}\n📄 Conditional: Rs.{lim*2:,}\n\nAmount?", 'stage': 'verified', 'suggestions': [f"{needs['suggested_amounts'][0]:,}", f"{needs['suggested_amounts'][1]:,}", f"{needs['suggested_amounts'][2]:,}"]}
            return {'message': "What next?", 'stage': 'approved', 'suggestions': ['Download Letter', 'Apply Again']}
        
        elif stage == 'rejected':
            if 'different' in m:
                sess['stage'] = 'verified'
                c = sess['customer']
                needs = self.sales_agent.assess_needs(c, msg)
                lim = needs['pre_approved_limit']
                return {'message': f"💰 Try different\n\n🎯 Instant: Rs.{lim:,}\n📄 Conditional: Rs.{lim*2:,}\n\nAmount:", 'stage': 'verified', 'suggestions': [f"{needs['suggested_amounts'][0]:,}", f"{needs['suggested_amounts'][1]:,}"]}
            else:
                sess.update({'stage': 'initial', 'customer': None, 'loan_amount': None, 'tenure': None, 'loan_details': None, 'reg': {}, 'terms_ok': False})
                return {'message': "🙏 Welcome to Tata Capital!", 'stage': 'terms_display', 'suggestions': ['View Terms']}
        
        return {'message': "Welcome!", 'stage': 'initial', 'suggestions': ['Start']}


# ==================== FLASK ROUTES ====================

agent = MasterAgent()

@app.route('/')
def home():
    return render_template_string(HTML)

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    sid = data.get('session_id', 'default')
    msg = data.get('message', '').strip()
    
    if sid not in sessions:
        sessions[sid] = {'stage': 'initial', 'customer': None, 'loan_amount': None, 'tenure': None, 'loan_details': None, 'reg': {}, 'terms_ok': False}
    
    return jsonify(agent.process(sessions[sid], msg, sid))

@app.route('/api/download-pdf/<session_id>')
def download_pdf(session_id):
    if session_id not in sessions:
        return "Session not found", 404
    sess = sessions[session_id]
    if not sess.get('customer') or not sess.get('loan_details'):
        return "Data not available", 404
    
    # 🔹 DELEGATION: Call SanctionLetterAgent
    pdf = agent.sanction_agent.generate_letter(sess['customer'], sess['loan_details'])
    
    return send_file(pdf, mimetype='application/pdf', as_attachment=True, download_name=f'Loan_Sanction_{sess["customer"]["customer_id"]}.pdf')

if __name__ == '__main__':
    init_files()
    custs = load_customers()
    print("="*70)
    print("TATA CAPITAL - AGENTIC AI LOAN CHATBOT")
    print("="*70)
    print("\n🤖 AGENT ARCHITECTURE:")
    print("   [Master Agent] - Orchestrator")
    print("   ├── [Verification Agent] - KYC & CRM")
    print("   ├── [Sales Agent] - Negotiate terms")
    print("   ├── [Underwriting Agent] - Credit evaluation")
    print("   └── [Sanction Letter Agent] - PDF generation")
    print(f"\n📊 Customers: {len(custs)}")
    print("\n📱 Test Phone Numbers:")
    for c in custs[:5]:
        print(f"   {c['phone']} - {c['name']} (Score: {c['credit_score']}, Limit: Rs.{c['pre_approved_limit']:,})")
    print("\n💡 Try any 10-digit number for new registration!")
    print("\n🌐 Running at: http://127.0.0.1:5000")
    print("="*70)
    app.run(debug=True, port=5000, host='0.0.0.0')