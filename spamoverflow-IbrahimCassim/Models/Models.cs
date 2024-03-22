using Microsoft.EntityFrameworkCore;
using Npgsql.EntityFrameworkCore.PostgreSQL;

namespace Models
{
    public class Emails
    {
        public string customer_id { get; set; }
        public string id { get; set; }
        public string created_at { get; set; }
        public string updated_at { get; set; }
        public string to { get; set; }
        public string from { get; set; }
        public string subject{ get; set; }
        public string status { get; set; }
        public bool malicious { get; set; }
        public string[] domains { get; set; }
        public string spamhammer { get; set; }
    }

    class EmailsDb : DbContext 
    {
        public EmailsDb(DbContextOptions<EmailsDb> options)
            : base(options) { }

        public DbSet<Emails> Emails => Set<Emails>();
    }
}