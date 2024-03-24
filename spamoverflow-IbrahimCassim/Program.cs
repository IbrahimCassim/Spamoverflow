using spamoverflow_IbrahimCassim;
//using spamoverflow_IbrahimCassim.Models;
using Models;

using Npgsql.EntityFrameworkCore.PostgreSQL;
using Microsoft.Extensions.Options;
using Microsoft.AspNetCore.Diagnostics.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore;
using spamoverflow_IbrahimCassim.Models;


var builder = WebApplication.CreateBuilder(args);
builder.Services.AddDbContext<EmailDb>(opt => opt.UseNpgsql(Environment.GetEnvironmentVariable("DB_CONN_BUILDER")));
//builder.Services.AddDbContext<TodoDb>(opt => opt.UseInMemoryDatabase("TodoList"));
//builder.Services.AddDbContext<EmailDb>(opt => opt.UseInMemoryDatabase("TodoList"));
//builder.Services.AddNpgsqlDataSource(Environment.GetEnvironmentVariable("DB_CONN_BUILDER"));
builder.Services.AddDatabaseDeveloperPageExceptionFilter();
var app = builder.Build();

app.MapGet("/", () => "Hello World!");
//app.MapGet("/test", async (TodoDb db) => await db.Todos.ToListAsync());

//app.ApplyMigrations();

app.MapEmailEndPoints();
//var api = app.MapGroup();

//Init initialised = new Init();x
//await initialised.initialiseDb();


app.Run();


