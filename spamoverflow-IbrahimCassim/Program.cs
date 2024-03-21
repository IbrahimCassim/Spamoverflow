using spamoverflow_IbrahimCassim.Models;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/", () => "Hello World!");



Init initialised = new Init();
await initialised.initialiseDb();


app.Run();
