import os
import json
import ollama


from resume_parser import ResumeParser
from skill_extractor import SkillExtractor
from domain_classifier import DomainClassifier
from ats_check import ATSScorer

class CLIRecruitmentApp:
    def __init__(self):
        self.root_dir = os.path.abspath(os.path.dirname(__file__))
        self.profile_json_path = os.path.join(self.root_dir, "documents", "user_profile.json")
        self.resume_json_path = os.path.join(self.root_dir, "documents", "resume.json")
        self.cover_json_path = os.path.join(self.root_dir, "documents", "cover_letter.json")
        self.model_name = "qwen3.5:latest"

    def load_profile(self) -> dict:
        if os.path.exists(self.profile_json_path):
            with open(self.profile_json_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save_profile(self, profile_data: dict):
        os.makedirs(os.path.dirname(self.profile_json_path), exist_ok=True)
        with open(self.profile_json_path, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, indent=2, ensure_ascii=False)

    def run(self):
        print("==================================================")
        print("JOB RECRUITMENT ASSISTANT - CLI INTERACTIVE MODE")
        print("==================================================")

        profile = self.load_profile()
        if profile:
            use_saved = input("Founded saved profile. Do you want to use it? (y/n): ").strip().lower()
            if use_saved != 'y':
                profile = self._input_new_profile()
        else:
            print("Profile not found.")
            profile = self._input_new_profile()

        # PASO 2: Parámetros de búsqueda de empleo
        print("\n--- Search Terms ---")
        country = input("In which country/region are you looking for employment?: ").strip()
        is_remote = input("Are you looking for remote work? (y/n): ").strip().lower() == 'y'
        job_title = input("What position or job title are you looking for? (e.g., Full Stack Engineer): ").strip()
        num_jobs = int(input("How many job postings do you want to simulate/process?: ").strip() or "3")

        # Simulación de lista de vacantes (Aquí conectarías tu motor de búsqueda o JobSpy)
        mock_jobs = [
            {
                "title": job_title,
                "company": f"Tech Corp {i+1}",
                "platform": "LinkedIn Jobs",
                "link": f"https://example.com/job/{i+1}"
            } for i in range(num_jobs)
        ]

        # PASO 3: Flujo interactivo UNO POR UNO
        print(f"\n🚀 Iniciando revisión de {len(mock_jobs)} vacantes en modo interactivo...\n")

        for idx, job in enumerate(mock_jobs, 1):
            print("--------------------------------------------------")
            print(f"📌 Vacante [{idx}/{len(mock_jobs)}]")
            print(f"Título    : {job['title']}")
            print(f"Empresa   : {job['company']}")
            print(f"Plataforma: {job['platform']}")
            print(f"Enlace    : {job['link']}")
            print("--------------------------------------------------")

            action = input("👉 ¿Qué deseas hacer? [1] Abrir / Evaluar vacante | [2] Pasar a la siguiente | [3] Salir: ").strip()
            
            if action == '3':
                print("👋 Saliendo del asistente. ¡Mucho éxito!")
                break
            elif action == '2':
                print("⏩ Pasando a la siguiente vacante...\n")
                continue
            elif action == '1':
                print("\n📋 Pega la descripción completa de la vacante (Job Description):")
                jd_text = input("-> ").strip()
                if not jd_text:
                    print("⚠️ Descripción vacía. Saltando vacante...\n")
                    continue

                apply_decision = input("¿Deseas postularte y evaluar el match para esta vacante? (s/n): ").strip().lower()
                if apply_decision != 's':
                    print("⏭️ Omitiendo postulación...\n")
                    continue

                # PASO 4: Evaluación de Match y Regla del 80%
                print("🤖 Analizando compatibilidad con IA local (Qwen)...")
                match_score = self._evaluate_match_with_llm(profile, jd_text)
                print(f"📊 Puntaje de Match Preliminar: {match_score}%")

                if match_score < 80:
                    print("❌ El match es menor al 80%. Volviendo al menú (baja compatibilidad con el perfil).\n")
                    continue

                print("🎉 ¡Excelente match (>=80%)! Procediendo a adaptar el CV...")

                # Generar JSON de CV optimizado (usando rule2.md)
                self._generate_optimized_cv(profile, jd_text)

                # Validar con Filtro ATS real
                pdf_path = os.path.join(self.root_dir, "documents", "CV_Antonio_Cruz.pdf") # Ajusta según tu PDF compilado
                if os.path.exists(pdf_path):
                    ats_score = self._run_ats_validation(pdf_path)
                    print(f"final score: {ats_score}/100")
                    
                    if ats_score < 80:
                        print("The score is below 80, You need to improve your CV.")
                        continue

                # Preguntar Cover Letter
                want_cl = input("Do you want to generate a Cover Letter for this company? (y/n): ").strip().lower() == 'y'
                if want_cl:
                    self._generate_cover_letter(job['company'], jd_text)
                    print(f"Cover Letter guardada en: {self.cover_json_path}")

                print("Archivos del CV y Cover Letter listos y actualizados en la carpeta 'documents/'.")

                cont = input("\nDo you want to continue with the next job posting? (y/n): ").strip().lower()
                if cont != 'y':
                    print("Finalizing session. See you soon!")
                    break
            print("\n")

    def _input_new_profile(self) -> dict:
        print("\n--- PROFILE CREATION COMPLETE ---")
        name = input("Full name: ").strip()
        email = input("Email: ").strip()
        summary = input("Professional Summary / Resume: ").strip()
        skills = input("Main Skills (comma-separated): ").split(",")
        
        profile = {
            "personal_info": {"name": name, "email": email},
            "summary": summary,
            "core_skills": [s.strip() for s in skills if s.strip()]
        }
        self.save_profile(profile)
        print("Saved profile successfully.")
        return profile

    def _evaluate_match_with_llm(self, profile: dict, jd: str) -> int:
        prompt = f"Analiza el siguiente perfil y la vacante. Devuelve ÚNICAMENTE un número entero del 0 al 100 que represente el porcentaje de match.\n\nPERFIL:\n{json.dumps(profile)}\n\nVACANTE:\n{jd}"
        try:
            res = ollama.chat(model=self.model_name, messages=[{"role": "user", "content": prompt}])
            content = res['message']['content'].strip()
            # Extraer número de la respuesta
            import re
            numbers = re.findall(r'\d+', content)
            return int(numbers[0]) if numbers else 50
        except Exception as e:
            print(f"Error en LLM: {e}")
            return 50

    def _generate_optimized_cv(self, profile: dict, jd: str):
        rule_content = self._load_rule("rule2.md")
        prompt = f"{rule_content}\n\nPERFIL BASE:\n{json.dumps(profile)}\n\nVACANTE:\n{jd}"
        try:
            res = ollama.chat(model=self.model_name, messages=[{"role": "user", "content": prompt}])
            clean_json = res['message']['content'].replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_json)
            with open(self.resume_json_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"✅ resume.json actualizado en {self.resume_json_path}")
        except Exception as e:
            print(f"❌ Error generando resume.json: {e}")

    def _generate_cover_letter(self, company_name: str, jd: str):
        rule_content = self._load_rule("rule3.md")
        prompt = f"{rule_content}\n\nEMPRESA: {company_name}\n\nVACANTE:\n{jd}"
        try:
            res = ollama.chat(model=self.model_name, messages=[{"role": "user", "content": prompt}])
            clean_json = res['message']['content'].replace("```json", "").replace("```", "").strip()
            data = json.loads(clean_json)
            with open(self.cover_json_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"❌ Error generando cover_letter.json: {e}")

    def _run_ats_validation(self, pdf_path: str) -> int:
        parser = ResumeParser()
        parsed_data = parser.parse(pdf_path, ".pdf")
        skills = SkillExtractor().extract(parsed_data['raw_text'])
        domain = DomainClassifier().classify(parsed_data['raw_text'], skills)
        analysis = ATSScorer().calculate_score(parsed_data, skills, domain, parsed_data['parsing_method'], parsed_data['ocr_confidence'])
        return analysis['score']

    def _load_rule(self, rule_file: str) -> str:
        path = os.path.join(self.root_dir, "rules", rule_file)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return f.read().strip()
        return ""

if __name__ == "__main__":
    app = CLIRecruitmentApp()
    app.run()