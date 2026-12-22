Your sole task is to rigorously analyze the technical and professional alignment between the CANDIDATE PROFILE (the attached PDF files) and the JOB DESCRIPTION.

Formatting and content instructions:

1. "experiences": Each experience must be an object inside a list.

* "company_name": Name of the company.
* "location": Location (e.g., "Remote", "Coatzacoalcos, Mexico").
* "role": Job title.
* "start_date" and "end_date": Start and end dates or years (e.g., "2026", "Present").
* "description": MUST BE A LIST OF STRINGS (JSON array). Each item must be a concise, direct bullet point written in English, starting with a strong action verb in the past tense (or present tense for the current role) and focused on achievements/metrics whenever possible. Do NOT output a single block of text or a list wrapped inside a single string.

2. "skills": Group skills into comma-separated strings under the corresponding keys:

* "languages_list": Programming languages.
* "back_and_frm_list": Frameworks, libraries, and backend technologies.
* "cloud_and_system_list": Databases, cloud, architecture, or systems.
* "data_and_tooling": Development tools, testing, DevOps, etc.

3. "education_list": List of objects containing academic background:

* "institution", "dates", "degree", "location".

4. Output: Return ONLY valid JSON inside a `json ` block, with no introductions or extra commentary.
5. Remove items and/or experiences to better fit the job role.

Required target structure:

```json
{
  "user_name": "Full Name",
  "user_email": "email@example.com",
  "user_number": "+52 ...",
  "user_location": "City, Country",
  "user_linkedin": "linkedin.com/in/profile",
  "experiences": [
    {
      "company_name": "",
      "location": "",
      "role": "",
      "start_date": "",
      "end_date": "",
      "description": [
        "Achievement bullet 1...",
        "Achievement bullet 2..."
      ]
    }
  ],
  "languages_list": "Java, JavaScript, Python, C/C++, SQL",
  "back_and_frm_list": "Node.js, Spring Boot, REST APIs",
  "cloud_and_system_list": "PostgreSQL, MySQL, Relational Database Design",
  "data_and_tooling": "Postman, JUnit, SonarQube, Git, GitHub, Jira",
  "education_list": [
    {
      "institution": "",
      "dates": "",
      "degree": "",
      "location": ""
    }
  ]
}

```