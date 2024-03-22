using Microsoft.AspNetCore.Mvc;
using Models;
using System.Web;
using System.Xml.Linq;
using Newtonsoft.Json;
using System.Text.Json.Nodes;
using System.Text.Json;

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

            app.MapGet("/api/v1/customers/{customer_id}/emails/{id}", (
                EmailDb Db,
                [FromRoute] string customer_id,
                [FromRoute] string id) =>
            {

                return;
            });

            app.MapPost("/api/v1/customers/{customer_id}/emails", async (
                EmailDb Db,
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
