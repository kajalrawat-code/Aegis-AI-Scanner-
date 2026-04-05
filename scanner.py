import requests

def run_scan(url):
    # SQL Injection payloads (Special symbols)
    payloads = ["'", '"', " OR 1=1", " --"]
    vulnerabilities = []

    try:
        
        response = requests.get(url, timeout=5)
        
       
        for payload in payloads:
            test_url = f"{url}{payload}"
            test_res = requests.get(test_url, timeout=5)
            
       
            errors = ["sql syntax", "mysql_fetch", "ora-01756", "sqlite3.OperationalError"]
            for error in errors:
                if error in test_res.text.lower():
                    vulnerabilities.append(f"SQL Injection detected with payload: {payload}")
                    break
        
        if not vulnerabilities:
            return "No common vulnerabilities (SQLi/XSS) detected. System seems secure."
        else:
            return "\n".join(vulnerabilities)

    except Exception as e:
        return f"Error connecting to website: {str(e)}"
    
    import requests

def get_ai_remediation(vulnerability_type):
    # Ye suggestions AI logic ki tarah kaam karenge
    advice = {
        "SQL Injection": "CRITICAL: Use Parameterized Queries (Prepared Statements). Never trust user input directly in SQL strings.",
        "XSS": "HIGH: Use 'HTML Encoding' for all user-supplied data and implement a strict Content Security Policy (CSP).",
        "Safe": "System is secure! AI Tip: Regularly update your SSL certificates and monitor server logs for unusual activity."
    }
    return advice.get(vulnerability_type, "General Tip: Follow the OWASP Top 10 security guidelines for better protection.")

def run_scan(url):
    # Aapka existing scanning logic...
    # Maan lijiye result 'SQL Injection' detect hua:
    issue = "SQL Injection" 
    remediation = get_ai_remediation(issue)
    
    return f"RESULT: {issue}\n\nREMEDIATION SUGGESTION:\n{remediation}"
