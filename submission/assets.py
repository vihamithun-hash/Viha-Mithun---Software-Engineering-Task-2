#This file has the AssetManager class, the one class that loads every image the game uses
#No screen opens an image file itself, they all just ask this shared AssetManager for the picture they need by filename, and get back something Tkinter can actually show

#This solves two problems. Tkinter only keeps an image showing on screen for as long as something in the program still has a reference to it. If you create an image and don't store it anywhere, Python can delete it in the background and the image just disappears for no obvious reason. AssetManager keeps every image it loads in self._image_cache for as long as the program runs, so this can't happen
#Loading and resizing the same file over and over is also wasteful, the heart icon alone gets asked for on every single question. Caching by filename and size means each image only actually gets read off disk and resized once

#This file uses Pillow (PIL), which is a third party library, to open and resize the jpg and png files and turn them into something Tkinter can show. Tkinter's own PhotoImage class cannot open jpg files or resize anything at all, which is why Pillow is needed here. This is recorded in the third party resource register

import os #This imports os, used to build the full file path for each image

from PIL import Image, ImageTk #This imports Image and ImageTk from Pillow, used to open, resize and convert images

#This class is for loading, resizing and caching every image the program uses
class AssetManager:

    def __init__(self, image_directory): #This function sets up the AssetManager when it gets created
        self.image_directory = image_directory #This is the folder every image actually lives in
        self._image_cache = {} #This dictionary stores every image that has already been loaded, so it never has to be loaded twice

    def load_image(self, filename, size=None): #This function returns a Tkinter ready image for the given filename
        cache_key = (filename, size) #This combines the filename and size into one key, since the same image might be needed at different sizes
        if cache_key in self._image_cache: #This only applies if this exact filename and size has already been loaded before
            return self._image_cache[cache_key] #This returns the already loaded image straight away, instead of loading it again

        file_path = os.path.join(self.image_directory, filename) #This builds the full path to the image file
        pil_image = Image.open(file_path).convert("RGBA") #This opens the image and converts it to RGBA, so every image behaves the same way once it reaches Tkinter, whether it started as a jpg with no transparency or a png with it

        if size is not None: #This only applies if a specific size was actually asked for
            pil_image = pil_image.resize(size, Image.LANCZOS) #This resizes the image to the size given

        tkinter_image = ImageTk.PhotoImage(pil_image) #This converts the image into something Tkinter can actually display
        self._image_cache[cache_key] = tkinter_image #This stores the image in the cache so it doesn't need loading again
        return tkinter_image

    def load_background_cropped_to_fill(self, filename, target_size): #This function returns the given image resized to fill target_size exactly, without stretching it out of shape
        #A normal resize just stretches the image to fit the exact width and height, which looks squashed if the image's original proportions don't match the window's, this is why backgrounds looked stretched before
        #This method scales the image up instead, keeping its original ratio, until it's just big enough to cover target_size completely, then crops the middle of it down to the exact size needed. It might lose a bit off the edges doing this, but it never looks distorted
        cache_key = (filename, target_size, "cropped_to_fill") #This builds a cache key just for this cropped version, kept separate from the normal load_image cache
        if cache_key in self._image_cache: #This only applies if this exact cropped version has already been made before
            return self._image_cache[cache_key]

        file_path = os.path.join(self.image_directory, filename) #This builds the full path to the image file
        pil_image = Image.open(file_path).convert("RGBA") #This opens the image and converts it to RGBA

        target_width, target_height = target_size #This splits target_size into its width and height
        source_width, source_height = pil_image.size #This gets the original image's width and height

        scale_factor = max(target_width / source_width, target_height / source_height) #This uses whichever scale factor is bigger, so the image ends up at least as big as target_size in both directions, using the smaller one instead would leave gaps around the edges
        scaled_width = round(source_width * scale_factor) #This works out the new width after scaling
        scaled_height = round(source_height * scale_factor) #This works out the new height after scaling
        pil_image = pil_image.resize((scaled_width, scaled_height), Image.LANCZOS) #This actually resizes the image to the new bigger size

        left = (scaled_width - target_width) // 2 #This works out how far in from the left edge to start cropping, so the crop is centred
        top = (scaled_height - target_height) // 2 #This works out how far down from the top to start cropping, so the crop is centred
        pil_image = pil_image.crop((left, top, left + target_width, top + target_height)) #This crops the image down to exactly target_size, taken from the centre

        tkinter_image = ImageTk.PhotoImage(pil_image) #This converts the cropped image into something Tkinter can actually display
        self._image_cache[cache_key] = tkinter_image #This stores it in the cache so it doesn't have to be redone next time
        return tkinter_image
