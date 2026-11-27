```python
def change_date_format(dt):
    from datetime import datetime
    return datetime.strptime(dt, "%Y-%m-%d").strftime("%d-%m-%Y")
```
