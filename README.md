### Installing necessary packages:  
* `pip install fastapi`
* `pip install "uvicorn[standard]"`  
* `pip install sqlalchemy`  
* `pip install pymysql`
* `pip install pytest`
* `pip install pytest-mock`
* `pip install httpx`
* `pip install cryptography`
### Run the server:
`uvicorn api.main:app --reload`
### Test API by built-in docs:
[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)


#### check api/dependencies/config.py for setup
#### NOTE: /docs works with empty tables, but POST /orders needs an existing customer
#### (foreign key). Insert one manually on MySQL until the customers/menu_items routers exist.
#### this will be fixed later with controllers/routers added for all schemas
#### this info also on main