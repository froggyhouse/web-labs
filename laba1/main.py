from fastapi import FastAPI

app = FastAPI()


@app.get('/')
def read_root():
    return {'message': 'Привет!'}


@app.get('/about')
def read_about():
    return {'student': 'Твое Имя', 'lab': 1, 'status': 'работает'}
