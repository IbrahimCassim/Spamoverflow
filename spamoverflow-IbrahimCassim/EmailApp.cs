using Microsoft.AspNetCore.Mvc;
using System.Web;
using System.Xml.Linq;

namespace spamoverflow_IbrahimCassim
{
    public static class EmailApp
    {
        public static void MapEmailEndPoints(this WebApplication app)
        {

            app.MapGet("/api/v1/health", () => "Hello World!");

            app.MapGet("/api/v1/customers/{customer_id}/emails", (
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
                [FromRoute] string customer_id,
                [FromRoute] string id,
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

            app.MapPost("/api/v1/customers/{customer_id}/emails", (
                [FromRoute] string customer_id) =>
            {
                return;
            });

            app.MapGet("/api/v1/customers/{customer_id}/reports/actors", (
                [FromRoute] string customer_id) =>
            {
                return;
            });

            app.MapGet("/api/v1/customers/{customer_id}/reports/domains", (
                [FromRoute] string customer_id) =>
            {
                return;
            });

            app.MapGet("/api/v1/customers/{customer_id}/reports/recipients", (
                [FromRoute] string customer_id) =>
            {
                return;
            });
        }
    }
}
