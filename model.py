import numpy as np
import pandas as pd
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Dense, Concatenate
from tensorflow.keras.optimizers import Adam
from sklearn.preprocessing import MinMaxScaler
import os

# Load dataset
current_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(current_dir, "ratings.csv")
ratings = pd.read_csv(file_path)

user_movie_matrix = ratings.pivot(index='userId',
                                  columns='movieId',
                                  values='rating').fillna(0)

num_users, num_movies = user_movie_matrix.shape
data = user_movie_matrix.values

scaler = MinMaxScaler()
data = scaler.fit_transform(data)

noise_dim = 50

# Generator
def build_generator():
    noise = Input(shape=(noise_dim,))
    user_input = Input(shape=(num_movies,))
    merged = Concatenate()([noise, user_input])
    x = Dense(128, activation='relu')(merged)
    output = Dense(num_movies, activation='sigmoid')(x)
    return Model([noise, user_input], output)

generator = build_generator()

# Simple training (lightweight)
generator.compile(optimizer=Adam(0.001), loss="binary_crossentropy")

def recommend_movies(user_index, top_n=3):
    user_vector = data[user_index].reshape(1, -1)
    noise = np.random.normal(0, 1, (1, noise_dim))
    generated = generator.predict([noise, user_vector], verbose=0)
    scores = generated.flatten()

    watched = user_vector.flatten()
    scores[watched > 0] = 0

    top_movies = scores.argsort()[-top_n:][::-1]
    return user_movie_matrix.columns[top_movies]
