# Portfolio 
## Set up Supabase (once)
1. Create a project at supabase.com.
2. SQL Editor: paste all of `supabase/schema.sql` and run it (tables, security rules, image buckets).
3. Authentication settings: turn OFF "Allow new users to sign up".
4. Authentication > Users > Add user: your email and a strong password, auto-confirmed.
5. SQL Editor, with your email:
   `insert into public.admin_users select id from auth.users where email = 'you@example.com';`
6. Create `.streamlit/secrets.toml` (never commit it) using the project URL and the anon/publishable key.
   Never use the service_role or secret key.

        [supabase]
        url = "https://YOUR-PROJECT.supabase.co"
        anon_key = "YOUR-ANON-KEY"

7. SQL Editor: run `supabase/002_contact.sql`, then `supabase/003_content_fields.sql`, once each.

## Run
`pip install -r requirements.txt`, then `streamlit run app.py`. The dashboard is at `/admin`.
A page refresh signs you out.

## Contact and email
1. Run the SQL files in order (see setup above).
2. Turn on 2-Step Verification for your Gmail account and create an app password.
3. Add to `.streamlit/secrets.toml`:

        [email]
        address = "you@gmail.com"
        app_password = "your app password"

## Deploy
1. Create a GitHub repository and push this folder. Check that `secrets.toml` is NOT in it.
2. At share.streamlit.io choose Create app, pick the repository, branch and `app.py`.
3. In Advanced settings, paste the contents of your `secrets.toml` into Secrets, then deploy.
4. Test every page, the dashboard at `/admin`, a contact message and a reply on the live address.
