# Quick MySQL Setup Notes

## Mac using Homebrew

```bash
brew install mysql
brew services start mysql
mysql -u root
```

Then inside MySQL:

```sql
ALTER USER 'root'@'localhost' IDENTIFIED BY 'your_password';
```

## Run schema

From project folder:

```bash
mysql -u root -p < sql/schema.sql
```

Then load data:

```bash
python src/load_data.py
```

Then start dashboard:

```bash
streamlit run app.py
```