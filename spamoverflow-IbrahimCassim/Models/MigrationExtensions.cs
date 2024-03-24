using Microsoft.EntityFrameworkCore;
using Models;
using System.Runtime.CompilerServices;

namespace spamoverflow_IbrahimCassim.Models
{
    public static class MigrationExtensions
    {
        public static void ApplyMigrations(this IApplicationBuilder app)
        {
            using IServiceScope scope = app.ApplicationServices.CreateScope();

            using EmailDb dbContext =
                scope.ServiceProvider.GetRequiredService<EmailDb>();

            dbContext.Database.Migrate();
        }
    }
}
