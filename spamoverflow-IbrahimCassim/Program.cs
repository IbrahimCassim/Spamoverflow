using spamoverflow_IbrahimCassim;
using spamoverflow_IbrahimCassim.Models;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

//app.MapGet("/", () => "Hello World!");

app.MapEmailEndPoints();
//var api = app.MapGroup();

Init initialised = new Init();
await initialised.initialiseDb();



app.Run();
