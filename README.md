# Campus Finds

Campus Finds is a Django university lost-and-found platform that helps students report, search for, and recover belongings around campus. It includes student accounts, lost and found reports with image uploads, item discovery, potential matches, and an administrator dashboard.

Potential matches use transparent text-similarity heuristics over report details; they are suggestions, not AI-generated identifications or confirmations.

## Local development

```powershell
python manage.py migrate
python manage.py runserver
```

Run the project checks and tests with:

```powershell
python manage.py check
python manage.py test
```
