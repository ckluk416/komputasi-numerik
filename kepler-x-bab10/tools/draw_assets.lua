-- Generate editable, original 64-pixel sprites and runtime strips.
local out = assert(app.params.output, "Pass the output directory")
local colors = {
  ink=0x101827, dark=0x213148, gray=0x3a5870, mid=0x64869a, light=0x9fb9ba,
  white=0xe3edd9, teal=0x2e9b9c, mint=0x67f6c5, sun=0xffcb76, fire=0xeb7e53,
  rust=0x863f53, red=0xfe8d73
}
local function color(name)
  local n = colors[name]
  return app.pixelColor.rgba(n >> 16, (n >> 8) & 255, n & 255, 255)
end
local function rect(img,x,y,w,h,c)
  for yy=y,y+h-1 do for xx=x,x+w-1 do img:drawPixel(xx,yy,color(c)) end end
end
local function parts(img,items,y)
  for _,r in ipairs(items) do rect(img,r[1],r[2]+y,r[3],r[4],r[5]) end
end
local function runner(img,i)
  local bob = ({0,-2,0,1,0,-2,0,1})[i]
  local lead = ({13,18,23,29,37,33,23,17})[i]
  local rear = ({36,32,28,22,15,19,25,31})[i]
  local function leg(x, near)
    local toe = near and 4 or 3
    rect(img,x-2,44+bob,9,14,"ink")
    rect(img,x,45+bob,5,11,near and "gray" or "dark")
    rect(img,x-2,56,12,5,"ink")
    rect(img,x,56,6+toe,3,near and "mid" or "gray")
  end
  leg(rear,false)
  leg(lead,true)
  parts(img,{
    {16,20,12,25,"ink"},{13,23,9,17,"dark"},{15,25,4,9,"fire"},
    {21,21,17,27,"ink"},{22,25,14,18,"gray"},{25,23,10,10,"teal"},
    {26,24,8,4,"mint"},{23,38,12,5,"dark"},{26,40,8,2,"sun"},
    {23,6,16,17,"ink"},{25,4,11,3,"ink"},{25,7,13,13,"light"},
    {25,9,4,9,"mid"},{28,13,11,5,"dark"},{31,14,8,2,"mint"},
    {39,14,2,5,"ink"},{32,19,6,2,"white"},
    {33,26,4,11,"ink"},{35,29,11,8,"ink"},{36,30,9,4,"mid"},
    {43,25,13,7,"ink"},{44,26,11,4,"teal"},{51,26,6,3,"mint"},
    {46,32,4,4,"sun"}
  },bob)
end
local function drone(img,i)
  local y=({0,-2,-1,1})[i]
  parts(img,{
    {10,25,44,11,"ink"},{7,28,50,4,"ink"},{15,21,34,5,"ink"},
    {22,17,20,5,"ink"},{14,26,36,8,"rust"},{18,23,28,4,"fire"},
    {26,19,12,4,"red"},{22,28,20,7,"dark"},{28,28,8,5,"sun"},
    {28,29,7,2,"white"},{11,31,7,4,"mid"},{47,31,7,4,"mid"},
    {24,36,16,4,"ink"},{28,39,8,3,"red"}
  },y)
  if i%2==0 then parts(img,{{13,36,4,4,"sun"},{48,36,4,4,"sun"}},y) end
end
local function build(name,count,draw)
  local sprite=Sprite(64,64,ColorMode.RGB)
  sprite.layers[1].name="Karakter"
  for i=1,count do
    local frame = i == 1 and sprite.frames[1] or sprite:newEmptyFrame()
    local image=Image(sprite.spec)
    draw(image,i)
    sprite:newCel(sprite.layers[1],frame,image,Point(0,0))
    frame.duration=0.09
  end
  local path=app.fs.joinPath(out,name)
  assert(sprite:saveAs(path..".aseprite"))
  app.activeSprite=sprite
  app.command.ExportSpriteSheet{
    ui=false, askOverwrite=false, recent=false, type=SpriteSheetType.HORIZONTAL,
    textureFilename=path..".png", trim=false, trimSprite=false
  }
  sprite:close()
end
build("runner",8,runner)
build("drone",4,drone)

