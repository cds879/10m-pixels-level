using System;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using Mono.Cecil;
using Mono.Cecil.Cil;
using static Mono.Cecil.Cil.OpCodes;

class StarfallPatch {
 const string Stock="b9043c2f3fb4038cef23176476039be1503d3796b5bc68c3a91506668b4fe087";
 const string Guard="IsStarfallWorld_V1", Finish="StarfallFinishOnLoad_V1";
 static string Hash(string file){using(var s=File.OpenRead(file))using(var h=SHA256.Create())return BitConverter.ToString(h.ComputeHash(s)).Replace("-","").ToLowerInvariant();}
 static void Need(bool ok,string why){if(!ok)throw new Exception(why);}
 static MethodDefinition M(TypeDefinition t,string n){return t.Methods.Single(x=>x.Name==n);}
 static FieldDefinition F(TypeDefinition t,string n){return t.Fields.Single(x=>x.Name==n);}
 static bool Field(Instruction i,string name){return i.OpCode==Ldfld && ((FieldReference)i.Operand).Name==name;}
 static MethodDefinition Add(TypeDefinition t,string name,TypeReference ret){
  var m=new MethodDefinition(name,MethodAttributes.Assembly|MethodAttributes.Static|MethodAttributes.HideBySig,ret);t.Methods.Add(m);return m;
 }
 static void Edit(ModuleDefinition a){
  var w=a.GetType("WorldManager");var pm=a.GetType("PointsManager");var pr=a.GetType("ProgressManager");
  var guard=Add(w,Guard,a.TypeSystem.Boolean);
  var il=guard.Body.GetILProcessor();var no=Instruction.Create(Ldc_I4_0);
  var world=F(w,"Instance");
  il.Emit(Call,M(a.GetType("SaveSlots"),"get_ActiveSlot"));il.Emit(Ldc_I4_0);il.Emit(Blt,no);
  il.Emit(Ldsfld,world);il.Emit(Brfalse,no);
  il.Emit(Ldsfld,world);il.Emit(Ldfld,F(w,"isMainMenu"));il.Emit(Brtrue,no);
  il.Emit(Ldsfld,world);il.Emit(Ldfld,F(w,"specialSeed"));il.Emit(Ldc_I4,761231);il.Emit(Bne_Un,no);
  il.Emit(Ldsfld,world);il.Emit(Ldfld,F(w,"perlinOffset"));il.Emit(Ldc_R4,4242.5f);il.Emit(Bne_Un,no);
  il.Emit(Ldsfld,world);il.Emit(Ldfld,F(w,"layoutUpgradeTileAmount"));il.Emit(Ldc_I4,269);il.Emit(Bne_Un,no);
  il.Emit(Ldc_I4_1);il.Emit(Ret);il.Append(no);il.Emit(Ret);

  // Only this recount sees a null artwork mask. The stock null path counts every mined tile.
  var count=M(w,"CountMinedTiles");il=count.Body.GetILProcessor();
  var mask=count.Body.Instructions.Single(i=>Field(i,"treasureFlags"));
  var next=mask.Next;Need(next.OpCode==Stloc_S,"Unexpected mask use");
  il.InsertBefore(next,Instruction.Create(Call,guard));il.InsertBefore(next,Instruction.Create(Brfalse,next));
  il.InsertBefore(next,Instruction.Create(Pop));il.InsertBefore(next,Instruction.Create(Ldnull));

  // Suppress the stock last-pixel silhouette only in the custom world.
  var fade=M(pr,"RefreshFadeImage");il=fade.Body.GetILProcessor();
  next=fade.Body.Instructions.Single(i=>Field(i,"fadeMaxAlpha")).Next;
  il.InsertBefore(next,Instruction.Create(Call,guard));il.InsertBefore(next,Instruction.Create(Brfalse,next));
  il.InsertBefore(next,Instruction.Create(Pop));il.InsertBefore(next,Instruction.Create(Ldc_R4,0f));

  // Replay the normal completion notification only for a genuinely cleared, unfinished save.
  var finish=Add(pm,Finish,a.TypeSystem.Void);il=finish.Body.GetILProcessor();
  var done=Instruction.Create(Ret);var instance=M(pm,"get_Instance");var progress=F(pr,"Instance");
  il.Emit(Call,guard);il.Emit(Brfalse,done);
  il.Emit(Ldsfld,F(a.GetType("EndingManager"),"ending"));il.Emit(Brtrue,done);
  il.Emit(Ldsfld,progress);il.Emit(Brfalse,done);
  il.Emit(Ldsfld,progress);il.Emit(Callvirt,M(pr,"get_EndTimeRecorded"));il.Emit(Brtrue,done);
  il.Emit(Call,instance);il.Emit(Brfalse,done);
  foreach(var n in new[]{"totalPixelsFromStart","totalPixelsMined"}){
   il.Emit(Call,instance);il.Emit(Ldfld,F(pm,n));il.Emit(Ldc_I4,10000000);il.Emit(Bne_Un,done);
  }
  var evt=F(pm,"OnAllPixelsCleared");
  var invoke=(MethodReference)M(pm,"PixelMined").Body.Instructions.Last(i=>i.OpCode==Callvirt).Operand;
  Need(invoke.Name=="Invoke" && invoke.DeclaringType.FullName==evt.FieldType.FullName,"Unexpected event");
  il.Emit(Call,instance);il.Emit(Ldfld,evt);il.Emit(Brfalse,done);
  il.Emit(Call,instance);il.Emit(Ldfld,evt);il.Emit(Ldc_I4,10000000);il.Emit(Callvirt,invoke);il.Append(done);
  var start=M(w.NestedTypes.Single(t=>t.Name=="<Start>d__134"),"MoveNext");
  var ready=start.Body.Instructions.Last(i=>i.OpCode==Stsfld && ((FieldReference)i.Operand).Name=="gameLoaded");
  Need(ready.Previous.OpCode==Ldc_I4_1 && ready.Next.OpCode==Ldc_I4_0,"Unexpected load sequence");
  start.Body.GetILProcessor().InsertAfter(ready,Instruction.Create(Call,finish));
 }
 static bool Marked(string path){
  using(var a=ModuleDefinition.ReadModule(path)){
   var w=a.GetType("WorldManager");var p=a.GetType("PointsManager");
   if(w==null || p==null || !w.Methods.Any(m=>m.Name==Guard)|| !p.Methods.Any(m=>m.Name==Finish))return false;
   foreach(var t in a.GetTypes())foreach(var m in t.Methods.Where(m=>m.HasBody)){
    foreach(var i in m.Body.Instructions.Where(i=>i.OpCode.OperandType==OperandType.ShortInlineBrTarget)){
     int delta=((Instruction)i.Operand).Offset-i.Offset-i.GetSize();
     Need(delta>=-128&&delta<128,"Branch out of range");
    }
   }
   return true;
  }
 }
 static int Main(string[] args){
  try{
   Need(args.Length==2 && new[]{"apply","restore","check"}.Contains(args[0]),"Usage: apply | restore | check followed by the Managed directory");
   string path=Path.Combine(Path.GetFullPath(args[1]),"Assembly-CSharp.dll"),backup=path+".starfall-original",tmp=path+"."+Guid.NewGuid()+".tmp";
   string hash=Hash(path);bool plain=hash==Stock;
   if(!plain)Need(Marked(path),"Unsupported game build. No changes made.");
   if(args[0]=="check" || (args[0]=="restore")==plain){Console.WriteLine(plain?"Supported original":"Starfall patch present");return 0;}
   try{
    if(plain){
     if(!File.Exists(backup))File.Copy(path,backup);
     Need(Hash(backup)==Stock,"Backup mismatch");
     using(var a=ModuleDefinition.ReadModule(path)){Edit(a);a.Write(tmp);}
     Need(Marked(tmp),"Patch validation failed");
    }else{
     Need(Hash(backup)==Stock,"Missing or invalid original backup");File.Copy(backup,tmp);
    }
    Need(Hash(path)==hash,"Game changed during patching");
    File.Replace(tmp,path,null);
    Console.WriteLine(plain?"Starfall fix installed":"Original restored");
   }finally{if(File.Exists(tmp))File.Delete(tmp);}
   return 0;
  }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
 }
}
