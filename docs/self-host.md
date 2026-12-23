# Run your own index

`index.json` is enough for most people. If you want to query the list, join it with your own inventory, or see how it changes week by week, load it into Postgres.

## 1. Get a database

Any Postgres 13 or newer works. We recommend [Neon](https://neon.com):

- **Free plan** that fits this list many times over (about 330 rows, plus one snapshot row per project per week).
- **Scales to zero**, so a database you query once a week costs nothing while idle.
- **Branches**: a copy of the database in about a second, so you can try a change without touching the real data. See [CONTRIBUTING.md](../CONTRIBUTING.md#changing-how-data-is-published).

To set it up:

1. Sign up at [neon.com](https://neon.com) and create a project.
2. On the project dashboard, click **Connect** and copy the connection string. It starts with `postgresql://` and ends with `sslmode=require`.

## 2. Load the list

```
pip install "psycopg[binary]"
export DATABASE_URL='postgresql://...'   # the string from step 1
python adoptable.py collect
python adoptable.py measure
python adoptable.py render
python adoptable.py publish
```

`publish` creates two tables if they don't exist:

| Table | What it holds |
|---|---|
| `projects` | One row per project, updated in place each run |
| `snapshots` | One row per project per day you publish, never overwritten |

Only `publish` needs a database or `psycopg`. Every other command still needs nothing but Python.

## 3. Ask it questions

Projects your company runs that need a maintainer (with your plugin list loaded into a table `ours`):

```sql
select p.name, p.installs, p.criticality
from projects p join ours o on o.plugin = p.name
where p.status = 'officially-seeking-maintainer'
order by p.installs desc;
```

Projects that left the list in the last month (most often because someone adopted them):

```sql
select name from snapshots
where taken_on = (select min(taken_on) from snapshots where taken_on >= current_date - 31)
except
select name from snapshots
where taken_on = (select max(taken_on) from snapshots);
```

## Keep it fresh

Put `DATABASE_URL` in your repository's Actions secrets and add `python adoptable.py publish` after `render` in a scheduled workflow. Keep the connection string out of the code: `.env` is for local use only and is never committed.
