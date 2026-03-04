import os
import numpy as np
import shutil
from PIL import Image, ImageFile, UnidentifiedImageError
import matplotlib
import matplotlib.pyplot as plt
from flask import Flask, render_template, request, send_from_directory
from flask_wtf import FlaskForm
from flask_wtf.recaptcha import RecaptchaField

ImageFile.LOAD_TRUNCATED_IMAGES = True
matplotlib.use('agg')
app = Flask(__name__)

app.config['SECRET_KEY'] = '123'
app.config['RECAPTCHA_PUBLIC_KEY'] = '6Lfc5v4rAAAAAMB1ceIYKmgV90eRWmcuBwirIhVV'
app.config['RECAPTCHA_PRIVATE_KEY'] = '6Lfc5v4rAAAAANhusaUtrqADZrApSRf38SntGjFG'
app.config['RECAPTCHA_USE_SSL'] = True


class MyForm(FlaskForm):
    recaptcha = RecaptchaField()


@app.route('/', methods=['GET', 'POST'])
def index():
    form = MyForm()
    if request.method == 'POST' and form.validate():
        clear_static_files()
        image1 = request.files['image1']
        image2 = request.files['image2']
        merge_type = request.form['merge_type']
        try:
            img1 = Image.open(image1).convert('RGB')
            img2 = Image.open(image2).convert('RGB')

            merged_img = merge_images(img1, img2, merge_type)
            merged_img.save('static/merged_image.jpg')

            plot_color_distribution(img1, img2, merged_img)

        except UnidentifiedImageError:
            return render_template('index.html', form=form, error='Неверный формат файла')

    return render_template(
        'index.html',
        form=form,
        orig_hist1='static/color_distribution_orig1.jpg',
        orig_hist2='static/color_distribution_orig2.jpg',
        new_hist='static/color_distribution_merged.jpg'
    )


# Очистка папки static
def clear_static_files():
    shutil.rmtree('static')
    os.makedirs('static')


# Склейка двух изображений
def merge_images(img1, img2, merge_type):
    if merge_type == 'vertical':
        # Склейка по вертикали — выравниваем по ширине
        width = max(img1.width, img2.width)
        img1 = img1.resize((width, img1.height))
        img2 = img2.resize((width, img2.height))
        merged = Image.new('RGB', (width, img1.height + img2.height))
        merged.paste(img1, (0, 0))
        merged.paste(img2, (0, img1.height))

    elif merge_type == 'horizontal':
        # Склейка по горизонтали — выравниваем по высоте
        height = max(img1.height, img2.height)
        img1 = img1.resize((img1.width, height))
        img2 = img2.resize((img2.width, height))
        merged = Image.new('RGB', (img1.width + img2.width, height))
        merged.paste(img1, (0, 0))
        merged.paste(img2, (img1.width, 0))

    return merged


# Отрисовка гистограмм
def plot_color_distribution(img1, img2, img_merged):

    # Гистограмма первого изображения
    img_array = np.array(img1)
    hist, bins = np.histogram(img_array.ravel(), 256, [0, 256])
    plt.bar(bins[:-1], hist)
    plt.xlabel('Color Value')
    plt.ylabel('Frequency')
    plt.title('Color Distribution')
    plt.savefig('static/color_distribution_orig1.jpg')
    plt.clf()

    # Гистограмма второго изображения
    img_array = np.array(img2)
    hist, bins = np.histogram(img_array.ravel(), 256, [0, 256])
    plt.bar(bins[:-1], hist)
    plt.xlabel('Color Value')
    plt.ylabel('Frequency')
    plt.title('Color Distribution')
    plt.savefig('static/color_distribution_orig2.jpg')
    plt.clf()

    # Гистограмма склеенного изображения
    img_array = np.array(img_merged)
    hist, bins = np.histogram(img_array.ravel(), 256, [0, 256])
    plt.bar(bins[:-1], hist)
    plt.xlabel('Color Value')
    plt.ylabel('Frequency')
    plt.title('Color Distribution')
    plt.savefig('static/color_distribution_merged.jpg')
    plt.clf()


@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)


if __name__ == '__main__':
    clear_static_files()
    app.run(debug=True)
