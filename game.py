import streamlit as st
from random import shuffle

st.title("Arrange the Letters")

# Custom CSS to style the UI
st.markdown(
    """
    <style>
    .container { text-align: center; }
    .image-box { border: 2px dashed #000; width: 200px; height: 200px; margin: 0 auto; display: inline-block; }
    .letter-box { border: 2px dashed #000; width: 50px; height: 50px; display: inline-block; margin: 5px; }
    .arrange-area { margin-top: 20px; }
    </style>
    """,
    unsafe_allow_html=True
)

# Sample data
image_url = "https://encrypted-tbn2.gstatic.com/images?q=tbn:ANd9GcQaU7O3R4sV-iR1iGcV2VaFxqai9Rr8BfQ_M8xXxaGry5yo2JRw6CzwJtTTcUlWDV_vLc35g6ePsiMb5nkr2EckqxxkFfKFBPa7DVK3e2uEyA"  # Replace with actual image URL
word = "LION"
letters = list(word)
shuffle(letters)

# Display image and instructions
st.markdown('<div class="container"><h3>Look at the pictures and arrange the words correctly</h3></div>', unsafe_allow_html=True)
st.markdown(f'<div class="image-box"><img src="{image_url}" width="180" height="180"></div>', unsafe_allow_html=True)
st.markdown('<div class="letter-box">L</div><div class="letter-box">I</div><div class="letter-box">N</div><div class="letter-box">O</div>', unsafe_allow_html=True)

# Arrange area with selectable boxes
st.markdown('<div class="arrange-area">', unsafe_allow_html=True)
arrange_slots = [st.selectbox(f"Slot {i+1}", options=[""] + letters, key=f"slot_{i}") for i in range(4)]
st.markdown('</div>', unsafe_allow_html=True)

# Check button
if st.button("Check Answer"):
    arranged_word = "".join(slot for slot in arrange_slots if slot)
    if arranged_word == word:
        st.success("Correct! Well done!")
    else:
        st.error("Try again!")

# Display arranged word
st.write("Your arrangement:", " ".join(slot for slot in arrange_slots if slot))