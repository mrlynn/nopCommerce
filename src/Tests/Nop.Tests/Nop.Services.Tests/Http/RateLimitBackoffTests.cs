using Nop.Services.Http;
using NUnit.Framework;

namespace Nop.Tests.Nop.Services.Tests.Http;

[TestFixture]
public class RateLimitBackoffTests
{
    [Test]
    public void GetDelay_UsesExponentialBackoff()
    {
        var baseDelay = TimeSpan.FromSeconds(1);

        Assert.That(RateLimitBackoff.GetDelay(1, baseDelay: baseDelay), Is.EqualTo(TimeSpan.FromSeconds(1)));
        Assert.That(RateLimitBackoff.GetDelay(2, baseDelay: baseDelay), Is.EqualTo(TimeSpan.FromSeconds(2)));
        Assert.That(RateLimitBackoff.GetDelay(3, baseDelay: baseDelay), Is.EqualTo(TimeSpan.FromSeconds(4)));
    }

    [Test]
    public void GetDelay_PrefersRetryAfterHeader()
    {
        var retryAfter = TimeSpan.FromSeconds(12);

        Assert.That(RateLimitBackoff.GetDelay(1, retryAfter), Is.EqualTo(retryAfter));
    }

    [Test]
    public void GetDelay_CapsAtMaxDelay()
    {
        var delay = RateLimitBackoff.GetDelay(10, baseDelay: TimeSpan.FromSeconds(1), maxDelay: TimeSpan.FromSeconds(30));

        Assert.That(delay, Is.EqualTo(TimeSpan.FromSeconds(30)));
    }

    [Test]
    public void TryParseRetryAfter_ParsesSeconds()
    {
        var parsed = RateLimitBackoff.TryParseRetryAfter(["15"], out var delay);

        Assert.That(parsed, Is.True);
        Assert.That(delay, Is.EqualTo(TimeSpan.FromSeconds(15)));
    }
}
