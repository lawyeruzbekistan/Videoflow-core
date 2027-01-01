# VidioFlow-Core — o‘zbekcha qo‘llanma

Matndan MP3 ovoz va provayder vaqt belgilariga asoslangan SRT subtitrlar
yaratadigan Python CLI dasturi. O‘zbek, rus va ingliz tillari uchun ovoz
variantlari mavjud. FFmpeg yordamida rasm va mavjud audio/subtitrlardan MP4
tayyorlash mumkin.

## Windows

1. Python 3.10 yoki undan yangi versiyani o‘rnating.
2. Arxivni oching; `Install_Windows.cmd` faylini ishga tushiring.
3. Papkada CMD yoki PowerShell oching:

```cmd
Run_Windows.cmd --list-voices
Run_Windows.cmd --text-file examples/uz.txt --lang uz --audio uz.mp3 --srt uz.srt --allow-online
Run_Windows.cmd --text-file examples/ru.txt --lang ru --audio ru.mp3 --srt ru.srt --allow-online
Run_Windows.cmd --text-file examples/en.txt --lang en --audio en.mp3 --srt en.srt --allow-online
```

Internet xizmatiga matn yuborish uchun `--allow-online` bayrog‘i shart.
Maxfiy matnlarni yubormang. Xizmat mavjudligini mahalliy kompyuteringizda
sinab ko‘ring. Ovozlar o‘zgarishi mumkin. API kaliti talab qilinmaydi.

FFmpeg PATH ichida bo‘lsa, o‘zingizga tegishli rasm bilan video tayyorlash:

```cmd
Run_Windows.cmd --assemble --image cover.png --audio uz.mp3 --srt uz.srt --video lesson.mp4
```

Sinov: `.venv\Scripts\python.exe -m unittest discover -s tests -v`.
Faqat haqiqiy muammolar, takliflar va kod o‘zgarishlari haqida GitHub'da
issue yoki pull request yuboring.
