from PIL import Image,ImageFont,ImageDraw
b=Image.new("RGB",(940,1370),"#101b21")
def caption(y,t):
 ImageDraw.Draw(b).text((20,y),t,font=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",24),fill="#bfeee4")
def frame(k):
 return Image.open('work/gen66_SLM61_'+k+'.png')
caption(12,'RA-85663    /    фото')
b.paste(Image.open('work/refgen16.png').crop((135,118,745,300)).resize((860,257),Image.Resampling.LANCZOS),(40,53))
caption(325,'СЛМ-61    /    v067    /    выключены')
b.paste(frame('day').crop((20,32,880,289)),(40,366))
caption(640,'СЛМ-61    /    имитация свечения в Blender')
b.paste(frame('lit').crop((20,32,880,289)),(40,680))
caption(952,'Корпус и накатка                                 Вид с кресла')
b.paste(frame('detail').crop((50,64,490,414)),(20,997))
b.paste(frame('seat').crop((184,34,624,384)),(480,997))
b.save('outputs/FE_GEN_v067.jpg',quality=96,subsampling=0)

