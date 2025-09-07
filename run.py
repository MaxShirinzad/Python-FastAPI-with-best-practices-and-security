import sys
from pathlib import Path

# اضافه کردن پوشه src به مسیر پایتون
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

if __name__ == "__main__":
    import uvicorn
    
    # اجرای برنامه با تنظیمات صحیح برای reload
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=["src"]  # فقط پوشه src را برای reload watch کند
    )