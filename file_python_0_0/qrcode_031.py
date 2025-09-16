def qrcode(text):
    import qrcode
    from string import ascii_letters
    from random import choice
    name_file = f'{"".join(choice(ascii_letters) for i in range(12))}.png'
    img = qrcode.make(text)
    img.save(name_file)
    
    return name_file