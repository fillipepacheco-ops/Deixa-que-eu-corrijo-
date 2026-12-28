# renderiza o resumo vertical e o horizontal juntos; chamar com: setsid nohup bash ambos.sh > ambos.log 2>&1 < /dev/null &
TK=1 python3 vertical.py part 0 9999 vp.mp4 &
python3 horizontal.py part 0 9999 hp.mp4 &
wait
echo fim > ambos.ok
