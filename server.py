from gradio_client import Client, handle_file
import shutil

print("WeShopAI sinab ko'rilmoqda...")
try:
    client = Client(
        "WeShopAI/WeShopAI-Virtual-Try-On",
        verbose=False,
        httpx_kwargs={"timeout": 300}
    )
    
    result = client.predict(
        main_image=handle_file("cloth.jpg"),
        background_image=handle_file("person.jpg"),
        api_name="/generate_image"
    )
    
    shutil.copy(result, "weshop_natija.png")
    print("✅ Saqlandi: weshop_natija.png")

except Exception as e:
    print(f"❌ Xato: {e}")