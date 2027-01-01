# VidioFlow-Core — краткое руководство

CLI-инструмент на Python для создания MP3-озвучки и SRT-субтитров на
узбекском, русском и английском языках. Таймкоды берутся из метаданных
сервиса синтеза речи. FFmpeg позволяет собрать MP4 из изображения,
аудио и переключаемых субтитров.

Требуется Python 3.10+. Установка и запуск:

```sh
python -m pip install .
vidioflow --list-voices
vidioflow --text-file examples/ru.txt --lang ru --allow-online --audio ru.mp3 --srt ru.srt
vidioflow --assemble --image cover.png --audio ru.mp3 --srt ru.srt --video lesson.mp4
python -m unittest discover -s tests -v
```

В Windows можно запустить Install_Windows.cmd и использовать Run_Windows.cmd.
Для сборки видео установите ffmpeg и ffprobe. Синтез требует интернета и
явного согласия (--allow-online): текст передаётся внешнему сервису Microsoft
через библиотеку edge-tts. Не отправляйте конфиденциальные данные.
В автономном режиме возможны тесты, просмотр списка голосов и сборка видео,
но не синтез речи. Лицензия MIT распространяется на код проекта, а не на
внешний сервис.
