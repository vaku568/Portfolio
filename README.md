# Personal Portfolio Website

A personal portfolio website built using Python, Streamlit, and Supabase. It provides a public platform to showcase professional information, projects, publications, internships, and achievements, along with a private admin dashboard for managing website content.

## Features

- Responsive portfolio with light and dark themes.
- Home, About, Projects, Publications, Internships, Achievements, and Contact pages.
- Private admin dashboard with Supabase authentication.
- Dynamic content management (add, edit, and delete).
- Contact form with secure message storage.
- Private admin inbox for viewing and replying to messages.
- Email notifications and reply functionality.
- Supabase database and storage integration.

## Technology Stack

- **Frontend:** Streamlit
- **Backend:** Python
- **Database:** Supabase PostgreSQL
- **Authentication:** Supabase Auth
- **File Storage:** Supabase Storage
- **Email:** Gmail SMTP
- **Version Control:** Git and GitHub
- **Deployment:** Streamlit Community Cloud

## Project Setup

### 1. Clone the Repository

```bash
git clone https://github.com/vaku568/Portfolio.git
cd Portfolio
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Supabase

1. Sign in to [Supabase](https://supabase.com/).
2. Open your existing portfolio project.
3. Navigate to the SQL Editor.
4. Run `supabase/schema.sql` to create the initial database tables, security policies, and storage configuration.
5. Open Authentication settings and disable public user sign-ups.
6. Navigate to Authentication → Users and create your admin account.
7. Add your admin user to the admin table using the following SQL, replacing the email with your actual admin email:

```sql
insert into public.admin_users
select id
from auth.users
where email = 'you@example.com';
```

8. Run the additional SQL scripts in the specified order:

```text
supabase/002_contact.sql
supabase/003_content_fields.sql
```

Run each script only once.

### 4. Configure Streamlit Secrets

Create a `.streamlit` folder in the project root.

Inside it, create `secrets.toml`:

```toml
[supabase]
url = "https://YOUR-PROJECT.supabase.co"
anon_key = "YOUR-ANON-OR-PUBLISHABLE-KEY"

[email]
address = "you@gmail.com"
app_password = "YOUR-GMAIL-APP-PASSWORD"
```

Replace the placeholder values with your actual credentials.

**Security Notes:**
- Never upload `secrets.toml` to GitHub.
- Never expose your Supabase service role or secret key.
- Use a Gmail App Password instead of your regular Gmail password.
- Keep all credentials in Streamlit secrets or environment variables.

### 5. Run the Application

Start the application using:

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal.

The admin dashboard is available at:

```text
http://localhost:8501/admin
```

Sign in using your configured Supabase admin account.

## Contact and Email Configuration

1. Enable 2-Step Verification on your Gmail account.
2. Generate a Gmail App Password.
3. Add your Gmail address and App Password to `.streamlit/secrets.toml`.
4. Test the contact form by submitting a sample message.
5. Verify that the admin receives the email notification.
6. Test the reply functionality from the admin dashboard.

## Deployment

The application can be deployed using Streamlit Community Cloud.

1. Push the project to your GitHub repository.
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/).
3. Sign in and select **Create app**.
4. Choose the GitHub repository `vaku568/Portfolio`.
5. Select the `main` branch.
6. Set the main file path to `app.py`.
7. Open Advanced settings and add your `secrets.toml` contents in the Secrets section.
8. Deploy the application.
9. Test all public pages, admin authentication, content management, contact messages, and email replies.

## Security

- Supabase Row Level Security (RLS) protects database records.
- Admin operations require authentication and appropriate authorization.
- Visitor messages remain private.
- Credentials are excluded from the Git repository.
- Public users can access only intended public portfolio content.

## Repository

GitHub: https://github.com/vaku568/Portfolio

## License

This project is intended for personal portfolio use.