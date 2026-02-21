from fpdf import FPDF
import json
import os

def generate_resume(student_data):
    """Generate a professional resume PDF with all resume builder sections."""
    
    # Create resumes directory if it doesn't exist
    resumes_dir = "static/resumes"
    if not os.path.exists(resumes_dir):
        os.makedirs(resumes_dir)
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "", 10)
    
    # ===== HEADER =====
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 8, student_data.get('name', 'N/A'), ln=True, align='C')
    
    # Contact Info
    pdf.set_font("Arial", '', 9)
    contact_parts = []
    if student_data.get('phone'):
        contact_parts.append(student_data['phone'])
    contact_parts.append(student_data.get('email', ''))
    if student_data.get('linkedin_url'):
        contact_parts.append("LinkedIn: " + student_data['linkedin_url'])
    if student_data.get('github_url'):
        contact_parts.append("GitHub: " + student_data['github_url'])
    
    pdf.cell(0, 6, " | ".join(contact_parts), ln=True, align='C')
    pdf.ln(3)
    
    # ===== PROFESSIONAL SUMMARY =====
    if student_data.get('professional_summary'):
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(0, 6, "PROFESSIONAL SUMMARY", ln=True)
        pdf.set_font("Arial", '', 10)
        pdf.multi_cell(0, 5, student_data['professional_summary'])
        pdf.ln(2)
    
    # ===== EDUCATION =====
    pdf.set_font("Arial", 'B', 11)
    pdf.cell(0, 6, "EDUCATION", ln=True)
    pdf.set_font("Arial", '', 10)
    
    # Current college info
    college_text = f"{student_data.get('branch', 'N/A')} | Yenepoya Institute of Technology"
    pdf.cell(0, 5, college_text, ln=True)
    pdf.cell(0, 5, f"CGPA: {student_data.get('cgpa', 'N/A')} | USN: {student_data.get('usn', 'N/A')}", ln=True)
    
    # Additional education
    if student_data.get('additional_education'):
        try:
            edu_list = json.loads(student_data['additional_education']) if isinstance(student_data['additional_education'], str) else student_data['additional_education']
            for edu in edu_list:
                if edu.get('degree'):
                    edu_text = f"{edu.get('degree', '')} | {edu.get('institution', '')}"
                    pdf.cell(0, 5, edu_text, ln=True)
                    if edu.get('grade'):
                        pdf.cell(0, 4, f"Grade: {edu['grade']} ({edu.get('start_year', '')}-{edu.get('end_year', '')})", ln=True)
        except:
            pass
    pdf.ln(2)
    
    # ===== WORK EXPERIENCE =====
    if student_data.get('work_experience'):
        try:
            work_list = json.loads(student_data['work_experience']) if isinstance(student_data['work_experience'], str) else student_data['work_experience']
            if work_list and any(w.get('title') or w.get('company') for w in work_list):
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(0, 6, "WORK EXPERIENCE", ln=True)
                pdf.set_font("Arial", '', 10)
                for work in work_list:
                    if work.get('title') or work.get('company'):
                        pdf.set_font("Arial", 'B', 10)
                        pdf.cell(0, 5, f"{work.get('title', '')} - {work.get('company', '')}", ln=True)
                        pdf.set_font("Arial", '', 9)
                        if work.get('duration'):
                            pdf.cell(0, 4, work['duration'], ln=True)
                        if work.get('description'):
                            pdf.multi_cell(0, 4, work['description'])
                        pdf.ln(1)
                pdf.ln(1)
        except:
            pass
    
    # ===== INTERNSHIPS =====
    if student_data.get('internships'):
        try:
            intern_list = json.loads(student_data['internships']) if isinstance(student_data['internships'], str) else student_data['internships']
            if intern_list and any(i.get('title') or i.get('company') for i in intern_list):
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(0, 6, "INTERNSHIPS", ln=True)
                pdf.set_font("Arial", '', 10)
                for intern in intern_list:
                    if intern.get('title') or intern.get('company'):
                        pdf.set_font("Arial", 'B', 10)
                        pdf.cell(0, 5, f"{intern.get('title', '')} - {intern.get('company', '')}", ln=True)
                        pdf.set_font("Arial", '', 9)
                        if intern.get('duration'):
                            pdf.cell(0, 4, intern['duration'], ln=True)
                        if intern.get('description'):
                            pdf.multi_cell(0, 4, intern['description'])
                        pdf.ln(1)
                pdf.ln(1)
        except:
            pass
    
    # ===== PROJECTS =====
    if student_data.get('detailed_projects'):
        try:
            proj_list = json.loads(student_data['detailed_projects']) if isinstance(student_data['detailed_projects'], str) else student_data['detailed_projects']
            if proj_list and any(p.get('name') for p in proj_list):
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(0, 6, "PROJECTS", ln=True)
                pdf.set_font("Arial", '', 10)
                for proj in proj_list:
                    if proj.get('name'):
                        pdf.set_font("Arial", 'B', 10)
                        pdf.cell(0, 5, proj['name'], ln=True)
                        pdf.set_font("Arial", '', 9)
                        if proj.get('technologies'):
                            pdf.cell(0, 4, f"Tech: {proj['technologies']}", ln=True)
                        if proj.get('description'):
                            pdf.multi_cell(0, 4, proj['description'])
                        if proj.get('link'):
                            pdf.cell(0, 4, f"Link: {proj['link']}", ln=True)
                        pdf.ln(1)
                pdf.ln(1)
        except:
            pass
    
    # ===== TECHNICAL SKILLS =====
    if student_data.get('technical_skills'):
        try:
            skills_list = json.loads(student_data['technical_skills']) if isinstance(student_data['technical_skills'], str) else student_data['technical_skills']
            if skills_list:
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(0, 6, "TECHNICAL SKILLS", ln=True)
                pdf.set_font("Arial", '', 10)
                for skill in skills_list:
                    if skill.get('category'):
                        pdf.set_font("Arial", 'B', 10)
                        pdf.cell(0, 5, f"{skill['category']}:", ln=True)
                        pdf.set_font("Arial", '', 9)
                        pdf.multi_cell(0, 4, skill.get('skills', ''))
                pdf.ln(1)
        except:
            pass
    
    # ===== CERTIFICATIONS =====
    if student_data.get('detailed_certifications'):
        try:
            cert_list = json.loads(student_data['detailed_certifications']) if isinstance(student_data['detailed_certifications'], str) else student_data['detailed_certifications']
            if cert_list and any(c.get('name') for c in cert_list):
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(0, 6, "CERTIFICATIONS", ln=True)
                pdf.set_font("Arial", '', 10)
                for cert in cert_list:
                    if cert.get('name'):
                        pdf.set_font("Arial", 'B', 10)
                        pdf.cell(0, 5, cert['name'], ln=True)
                        pdf.set_font("Arial", '', 9)
                        if cert.get('issuer'):
                            pdf.cell(0, 4, f"Issuer: {cert['issuer']}", ln=True)
                        if cert.get('date'):
                            pdf.cell(0, 4, f"Date: {cert['date']}", ln=True)
                pdf.ln(1)
        except:
            pass
    
    # ===== LANGUAGES =====
    if student_data.get('languages'):
        try:
            lang_list = json.loads(student_data['languages']) if isinstance(student_data['languages'], str) else student_data['languages']
            if lang_list and any(l.get('name') for l in lang_list):
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(0, 6, "LANGUAGES", ln=True)
                pdf.set_font("Arial", '', 10)
                for lang in lang_list:
                    if lang.get('name'):
                        pdf.cell(0, 5, f"{lang['name']} - {lang.get('proficiency', 'Not specified')}", ln=True)
                pdf.ln(1)
        except:
            pass
    
    # ===== ACHIEVEMENTS =====
    if student_data.get('achievements'):
        try:
            ach_list = json.loads(student_data['achievements']) if isinstance(student_data['achievements'], str) else student_data['achievements']
            if ach_list and any(a.get('title') for a in ach_list):
                pdf.set_font("Arial", 'B', 11)
                pdf.cell(0, 6, "AWARDS & ACHIEVEMENTS", ln=True)
                pdf.set_font("Arial", '', 10)
                for ach in ach_list:
                    if ach.get('title'):
                        pdf.cell(0, 5, f"• {ach['title']} ({ach.get('year', '')})", ln=True)
                        if ach.get('description'):
                            pdf.multi_cell(0, 4, f"  {ach['description']}")
                pdf.ln(1)
        except:
            pass
    
    # Save the PDF
    file_path = f"{resumes_dir}/{student_data['usn']}_resume.pdf"
    pdf.output(file_path)
    return file_path