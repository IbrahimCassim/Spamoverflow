using Microsoft.AspNetCore.Mvc;
using Models;
using System.Web;
using System.Xml.Linq;
using Newtonsoft.Json;
using System.Text.Json.Nodes;
using System.Text.Json;
using System.Xml;
using System.Linq;
using System.Text.RegularExpressions;
using spamoverflow_IbrahimCassim;
using Npgsql.EntityFrameworkCore.PostgreSQL;
using Microsoft.Extensions.Options;
using Microsoft.AspNetCore.Diagnostics.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore;
using Npgsql;

namespace spamoverflow_IbrahimCassim
{
    public static class EmailApp
    {
        public static void MapEmailEndPoints(this WebApplication app)
        {

            app.MapGet("/api/v1/health", () => "Hello World!");

            app.MapGet("/api/v1/customers/{customer_id}/emails", (
                EmailDb Db,
                [FromRoute] string customer_id,
                [FromQuery(Name = "limit")] int limit,
                [FromQuery(Name = "offset")] int offset,
                [FromQuery(Name = "start")] string start,
                [FromQuery(Name = "end")] string end,
                [FromQuery(Name = "from")] string from,
                [FromQuery(Name = "to")] string to,
                [FromQuery(Name = "state")] string state,
                [FromQuery(Name = "only_malicious")] bool only_malicious) =>
            {
                
                return;
            });

            app.MapGet("/api/v1/customers/{customer_id}/emails/{id}", async (
                EmailDb db,
                [FromRoute] string customer_id,
                [FromRoute] string id) =>
            {
                return Results.Ok(Environment.GetEnvironmentVariable("DB_CONN_BUILDER"));
                //return await db.Emails.ToListAsync();
            });

            app.MapPost("/api/v1/customers/{customer_id}/emails", async (
                EmailDb db,
                [FromRoute] string customer_id,
                [FromBody] Email email) =>
            {
                ////JsonNode forecastNode = JsonNode.Parse(jsonString)!;
                ////dictionary of dictionaries, because metadata and contents
                //var objects = JsonConvert.DeserializeObject<Dictionary<
                //                                                Dictionary<string,string>, 
                //                                                Dictionary<string, string>
                //                                                >>((string)jsonString);
                //Results.Json(objects);
                //////string pattern = @"^(((?!-))(xn--|_)?[a-z0-9-]{0,61}[a-z0-9]{1,1}\.)*(xn--)?([a-z0-9][a-z0-9\-]{0,60}|[a-z0-9-]{1,30}\.[a-z]{2,})$";
                //////Regex rg = new Regex(pattern);
                //////MatchCollection matchedDomains = rg.Matches(email.contents.body);

                //////email.domains = matchedDomains
                //////                            .Cast<Match>()
                //////                            .Select(m => m.Value)
                //////                            .ToArray();


                //////email.customer_id = customer_id;
                //////email.created_at = XmlConvert.ToString(DateTime.Now, XmlDateTimeSerializationMode.Local);
                //////email.status = "pending";

                //TODO: PROCESS THIS INTO SPAM HAMMER

                //connection.Ema
                db.Emails.Add(email);
                await db.SaveChangesAsync();
                return Results.Ok(email);
            });

            app.MapGet("/api/v1/customers/{customer_id}/reports/actors", (
                EmailDb Db,
                [FromRoute] string customer_id) =>
            {
                return;
            });

            app.MapGet("/api/v1/customers/{customer_id}/reports/domains", (
                EmailDb Db,
                [FromRoute] string customer_id) =>
            {
                return;
            });

            app.MapGet("/api/v1/customers/{customer_id}/reports/recipients", (
                EmailDb Db,
                [FromRoute] string customer_id) =>
            {
                return;
            });
        }
    }

    public class Input
    {
        public string Raw_String { get; set; }

        public override string ToString()
        {
            return this.Raw_String;     
        }
    }
}
